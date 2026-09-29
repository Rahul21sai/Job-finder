"""Local web UI over the same core.

Every route calls the same functions the CLI does: tailor.run, store, scoring.
The UI is a skin, never a fork. Nothing here reimplements pipeline logic.

Run with:  python jf.py serve
"""
from __future__ import annotations

import asyncio
import json
import threading
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

from . import (compiler, config, eligibility, llm, notify, referrals, scoring,
               store, tailor)
from .discover import manual, run_sources
from .discover.base import dedupe
from .profile import load_profile

app = FastAPI(title="Job Finder")

# Long-running work (a find sweep, a tailor) is pushed to a thread so the page
# stays responsive; progress is polled from /api/task.
_TASKS: dict[str, dict] = {}
_LOCK = threading.Lock()


def _set_task(name: str, **fields) -> None:
    with _LOCK:
        _TASKS.setdefault(name, {})
        _TASKS[name].update(fields)


def _get_task(name: str) -> dict:
    with _LOCK:
        return dict(_TASKS.get(name, {"state": "idle"}))


# ── API ──────────────────────────────────────────────────────────────────────
@app.get("/api/status")
def api_status():
    engine = compiler.find_engine()
    provider, spec = llm.resolve_provider(None)
    key_ok, key_msg = llm.check_key(provider)
    profile = load_profile()
    with store.session() as conn:
        jobs = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        apps = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
    return {
        "engine": engine.kind if engine else None,
        "engine_path": engine.path if engine else None,
        "provider": provider,
        "model": spec["model"],
        "key_ok": key_ok,
        "key_message": key_msg,
        "author": profile.author,
        "master": profile.master_tex_path,
        "jobs": jobs,
        "applications": apps,
        "boards": (len(config.GREENHOUSE_BOARDS) + len(config.LEVER_BOARDS)
                   + len(config.ASHBY_BOARDS)),
    }


@app.get("/api/gate")
def api_gate(limit: int = 60):
    """Every bucket in one call, plus the counts the verdict line needs.

    One request rather than three because the page's whole first screen is a
    single statement about the morning, and assembling it from three in-flight
    responses would make it flicker between wrong answers.
    """
    def rows(bucket):
        out = []
        for row in store.list_by_eligibility(conn, bucket, limit):
            try:
                why = json.loads(row["eligibility_reasons"] or "[]")
            except (json.JSONDecodeError, TypeError):
                why = []
            out.append({
                "id": row["id"], "company": row["company"],
                "title": row["title"], "location": row["location"] or "",
                "url": row["url"] or "", "source": row["source"],
                "fit": round(row["fit_score"] or 0),
                "status": row["status"], "reasons": why,
                "gap": _gap_from(why),
                # Whether the years evidence came from the posting or from the
                # model. Both reach `eligible`; they are not equally strong.
                "inferred": eligibility.rests_on_inference(why),
            })
        return out

    with store.session() as conn:
        counts = {
            b: conn.execute(
                "SELECT COUNT(*) FROM jobs WHERE eligibility = ?", (b,)
            ).fetchone()[0] for b in eligibility.BUCKETS
        }
        counts["ungated"] = conn.execute(
            "SELECT COUNT(*) FROM jobs WHERE eligibility IS NULL"
        ).fetchone()[0]
        return {"counts": counts,
                "eligible": rows("eligible"),
                "needs_eyeball": rows("needs_eyeball")}


def _gap_from(reasons) -> str | None:
    """The level gap, pulled out of the gate's own reason text for the gutter.

    The gate records "title proximity: level 1.5, gap 0.5" as prose because that
    is what a human needs to read. The gutter needs just the number, and
    re-deriving it here would mean two places computing the same thing and
    eventually disagreeing - so it is parsed back out rather than recomputed.
    """
    import re
    for reason in reasons:
        match = re.search(r"gap\s+([0-9.]+)", str(reason))
        if match:
            value = float(match.group(1))
            return "0" if value == 0 else f"+{value:g}"
    return None


@app.get("/api/referrals/{job_id}")
def api_referrals(job_id: int):
    with store.session() as conn:
        job = store.get_job(conn, job_id)
    if job is None:
        raise HTTPException(404, "no such job")
    contacts = referrals.load_contacts(config.DATA_DIR / "referrals")
    ranked = referrals.rank(contacts, job)
    return {
        "company": job["company"], "title": job["title"],
        "have_contacts": bool(contacts),
        "contacts": [{"name": c.name, "score": score, "why": why,
                      "source": c.source} for c, score, why in ranked],
    }


def _rate(part, whole) -> float | None:
    """A percentage, or None when nothing was sent through that channel.

    Derived here rather than in the browser for the same reason every other
    number in this system is: 0 of 0 is not 0%, and the whole point of the
    channel view is a 36x gap between two rates, so they are computed once,
    next to the counts they come from.
    """
    part, whole = int(part or 0), int(whole or 0)
    return None if not whole else round(part * 100 / whole, 1)


# Escalating doubt: a sub-hour reply is a form-answer knockout, days means a
# human read it, silence means queue filtering.
_LATENCY_ORDER = ("knockout", "human", "silence")


@app.get("/api/channels")
def api_channels():
    """Conversion per channel, plus what the response latency implies.

    All three latency buckets are returned even at zero. A bucket that vanishes
    reads as missing data, whereas "0 knockouts" is itself a finding - it says
    the form answers are not what is ending these applications.
    """
    with store.session() as conn:
        funnel = [dict(r) for r in store.channel_funnel(conn)]
        seen = {str(r["bucket"]): r["n"]
                for r in store.response_latency_buckets(conn)}
    for row in funnel:
        row["reply_rate"] = _rate(row.get("responded"), row.get("sent"))
        row["interview_rate"] = _rate(row.get("interviews"), row.get("sent"))
    return {
        "funnel": funnel,
        "latency": [{"bucket": b, "n": int(seen.get(b, 0))}
                    for b in _LATENCY_ORDER],
        "sent": sum(int(r.get("sent") or 0) for r in funnel),
    }


@app.get("/api/digest")
def api_digest():
    from datetime import date
    with store.session() as conn:
        eligible = [dict(r) for r in store.list_by_eligibility(
            conn, "eligible", 200)]
        eyeball = [dict(r) for r in store.list_by_eligibility(
            conn, "needs_eyeball", 300)]
    return {"text": notify.format_digest(eligible, eyeball,
                                         when=date.today().isoformat()),
            "can_send": notify.configured(config)}


@app.post("/api/digest/send")
def api_digest_send():
    payload = api_digest()
    if not payload["can_send"]:
        raise HTTPException(400, "TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set")
    return {"sent": notify.send(payload["text"], config)}


# The gate's own bucket names, as SQL. 'ungated' is not a bucket the gate
# writes - it is the absence of one, which is a different thing from rejected
# and has to stay visibly different or unassessed rows look ruled out.
_BUCKET_SQL = {
    "eligible": "eligibility = 'eligible'",
    "needs_eyeball": "eligibility = 'needs_eyeball'",
    "rejected": "eligibility = 'rejected'",
    "ungated": "eligibility IS NULL",
}

# Deliberately the same ordering as store.list_jobs: the filtered board and the
# CLI's list must not disagree about which requisition is first.
_JOBS_ORDER = " ORDER BY fit_score DESC NULLS LAST, last_seen DESC LIMIT ?"


def _jobs_where(min_score: float, bucket: str, q: str) -> tuple[str, list]:
    where, params = ["fit_score >= ?"], [min_score]
    if bucket in _BUCKET_SQL:
        where.append(_BUCKET_SQL[bucket])
    if q:
        where.append("(company LIKE ? OR title LIKE ? OR location LIKE ?)")
        params += [f"%{q}%"] * 3
    return " AND ".join(where), params


def _ruled_out_on(reasons) -> str | None:
    """Which check a requisition failed first, from the gate's own reason text.

    The gate puts its rejections at the front of the reason list, so reasons[0]
    of a rejected row *is* the first failing check. That ordering is the only
    reliable signal available: a years note reads identically whether it passed
    or failed ("requires 0y, has 0.0y"), so anything past the first entry
    cannot be classified without re-running the gate - which is the one thing
    this file must never do.
    """
    first = str((reasons or [""])[0]).lower()
    if first.startswith("fixed-term"):
        return "contract type"
    if first.startswith("location") or first.startswith("remote but"):
        return "location"
    if "over the" in first and first.startswith("title proximity"):
        return "level"
    if first.startswith("requires ") or first.startswith("classifier band"):
        return "years"
    return None


@app.get("/api/jobs/counts")
def api_jobs_counts(min_score: float = 55.0, q: str = ""):
    """How many rows sit in each bucket under the current text and fit filter.

    The bucket selector carries these numbers rather than a separate chart,
    because the census *is* the finding: 7,296 ruled out against 83 waiting and
    0 eligible is the shape of the market at this level, and a filter you have
    to try one option at a time to discover buries it.
    """
    clause, params = _jobs_where(min_score, "", q.strip())
    with store.session() as conn:
        buckets = {
            name: conn.execute(
                f"SELECT COUNT(*) FROM jobs WHERE {clause} AND {sql}",
                params).fetchone()[0]
            for name, sql in _BUCKET_SQL.items()
        }
        total = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
    return {"buckets": buckets, "matched": sum(buckets.values()),
            "total": total}


@app.get("/api/jobs")
def api_jobs(limit: int = 40, min_score: float = 55.0, bucket: str = "",
             q: str = ""):
    """The whole board, filtered, with the gate's verdict on every row.

    Narrowing happens in SQL, not in Python: there are 7,379 rows, so filtering
    a page after the LIMIT would hand back a page of the wrong requisitions.
    """
    clause, params = _jobs_where(min_score, bucket, q.strip())
    with store.session() as conn:
        rows = conn.execute("SELECT * FROM jobs WHERE " + clause + _JOBS_ORDER,
                            [*params, limit]).fetchall()
    out = []
    for r in rows:
        try:
            gate_reasons = json.loads(r["eligibility_reasons"] or "[]")
        except (json.JSONDecodeError, TypeError):
            gate_reasons = []
        out.append(
            {"id": r["id"], "score": r["fit_score"], "company": r["company"],
             "title": r["title"], "location": r["location"], "url": r["url"],
             "source": (r["source"] or "").split(":")[0], "status": r["status"],
             "reasons": json.loads(r["fit_reasons"]) if r["fit_reasons"] else [],
             "eligibility": r["eligibility"],
             "ruled_out_on": (_ruled_out_on(gate_reasons)
                              if r["eligibility"] == "rejected" else None),
             "why": gate_reasons[0] if gate_reasons else "",
             "has_description": bool((r["description"] or "").strip())})
    return out


@app.get("/api/applications")
def api_applications(limit: int = 60):
    with store.session() as conn:
        rows = store.list_applications(conn, limit=limit)
    return [
        {"id": r["id"], "company": r["company"], "role": r["role"],
         "coverage": r["ats_coverage"], "pages": r["page_count"],
         "outcome": r["outcome"], "created": (r["created_at"] or "")[:10],
         "pdf": r["pdf_path"], "url": r["job_url"],
         # channel and applied_at are what make the funnel readable; a row with
         # no applied_at is a PDF on disk, not an application, and the pipeline
         # has to say so rather than quietly counting it as sent.
         "channel": r["channel"] or "",
         "applied": (r["applied_at"] or "")[:10],
         "response_kind": r["response_kind"] or "",
         "keywords": json.loads(r["keywords"]) if r["keywords"] else [],
         "guards": json.loads(r["guard_report"]) if r["guard_report"] else []}
        for r in rows
    ]


@app.get("/api/keywords")
def api_keywords(limit: int = 40):
    profile = load_profile()
    have = " ".join(profile.skills).lower()
    with store.session() as conn:
        rows = store.keyword_frequency(conn, limit=limit)
        outcomes = [dict(r) for r in store.coverage_by_outcome(conn)]
    return {"keywords": [{"keyword": k, "count": n, "on_cv": k in have}
                         for k, n in rows],
            "coverage_by_outcome": outcomes}


@app.post("/api/outcome")
def api_outcome(application_id: int = Form(...), outcome: str = Form(...)):
    if outcome not in store.OUTCOMES:
        raise HTTPException(400, f"outcome must be one of {store.OUTCOMES}")
    with store.session() as conn:
        store.set_outcome(conn, application_id, outcome)
    return {"ok": True}


@app.get("/api/task/{name}")
def api_task(name: str):
    return _get_task(name)


@app.get("/api/pdf/{application_id}")
def api_pdf(application_id: int):
    with store.session() as conn:
        row = conn.execute("SELECT pdf_path FROM applications WHERE id = ?",
                           (application_id,)).fetchone()
    if not row or not row["pdf_path"] or not Path(row["pdf_path"]).exists():
        raise HTTPException(404, "no PDF for that application")
    return FileResponse(row["pdf_path"], media_type="application/pdf")


@app.post("/api/find")
async def api_find(min_score: float = Form(55.0)):
    if _get_task("find").get("state") == "running":
        return JSONResponse({"error": "a search is already running"}, 409)

    def work():
        _set_task("find", state="running", notes=[], found=0, new=0)
        try:
            profile = load_profile()
            postings, notes = run_sources(profile, config)
            postings = [p for p in postings if p.title and p.company]
            for posting in postings:
                posting.fit_score, posting.fit_reasons = scoring.fit_score(
                    posting, profile)
            unique = dedupe(postings)
            new = 0
            with store.session() as conn:
                for posting in unique:
                    _, is_new = store.upsert_job(conn, posting)
                    new += int(is_new)
            _set_task("find", state="done", notes=notes,
                      found=len(postings), unique=len(unique), new=new)
        except Exception as exc:  # noqa: BLE001 - surfaced to the UI
            _set_task("find", state="error",
                      error=f"{type(exc).__name__}: {exc}")

    await asyncio.to_thread(lambda: threading.Thread(target=work,
                                                     daemon=True).start())
    return {"started": True}


@app.post("/api/tailor")
async def api_tailor(job_id: int = Form(None), company: str = Form(None),
                     role: str = Form(None), jd_text: str = Form(None),
                     skip_compile: bool = Form(False),
                     allow_new_claims: bool = Form(False)):
    if _get_task("tailor").get("state") == "running":
        return JSONResponse({"error": "a tailoring run is already going"}, 409)

    def work():
        _set_task("tailor", state="running", label=f"{role} at {company}")
        try:
            profile = load_profile()
            jd = jd_text or ""
            resolved_company, resolved_role = company, role
            if job_id:
                with store.session() as conn:
                    job = store.get_job(conn, job_id)
                if job is None:
                    raise ValueError(f"no job with id {job_id}")
                resolved_company = company or job["company"]
                resolved_role = role or job["title"]
                jd = job["description"] or ""
                if len(jd) < 400 and job["url"]:
                    jd = manual.jd_from_url(job["url"])
                    with store.session() as conn:
                        conn.execute(
                            "UPDATE jobs SET description = ? WHERE id = ?",
                            (jd, job_id))
            if len(jd) < 200:
                raise ValueError("not enough job description text to tailor "
                                 f"against ({len(jd)} chars)")

            result = tailor.run(profile, jd, resolved_company, resolved_role,
                                skip_compile=skip_compile,
                                allow_new_claims=allow_new_claims, quiet=True)
            with store.session() as conn:
                app_id = store.record_application(
                    conn, job_id=job_id, company=result.company,
                    role=result.role, pdf_path=result.pdf_path,
                    tex_path=result.tex_path, subject=result.subject,
                    keywords=result.keywords, ats_coverage=result.coverage,
                    page_count=result.page_count,
                    guard_report=result.guard_report,
                    provider=result.provider, model=result.model,
                    input_tokens=result.input_tokens,
                    output_tokens=result.output_tokens)
            _set_task("tailor", state="done", application_id=app_id,
                      coverage=result.coverage, pages=result.page_count,
                      subject=result.subject, keywords=result.keywords,
                      missing=result.missing_keywords,
                      changes=result.changes_summary,
                      guards=result.guard_report,
                      pdf=bool(result.pdf_path), tex=result.tex_path)
        except tailor.TailorAborted as exc:
            _set_task("tailor", state="blocked", error=str(exc),
                      guards=exc.guard_report, tex=exc.tex_path)
        except Exception as exc:  # noqa: BLE001
            _set_task("tailor", state="error",
                      error=f"{type(exc).__name__}: {exc}")

    await asyncio.to_thread(lambda: threading.Thread(target=work,
                                                     daemon=True).start())
    return {"started": True}


# ── Page ─────────────────────────────────────────────────────────────────────
@app.get("/status", response_class=HTMLResponse)
def status_doc():
    """The written status document, served so it is readable from a phone too."""
    path = config.ROOT / "docs" / "status.html"
    if not path.exists():
        raise HTTPException(404, "docs/status.html is not in this checkout")
    return HTMLResponse(path.read_text(encoding="utf-8"))


@app.get("/", response_class=HTMLResponse)
def index():
    return HTMLResponse(_PAGE)


_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Job Finder</title>
<style>
  /* Req Radar. A scarcity instrument, not a job board.
     98.9% of what this fetches is ruled out and most mornings hold zero
     eligible requisitions, so the design's hardest job is making "nothing
     today" read as the instrument working rather than as a failure.

     The one rule that does the work: --signal (pine) marks an eligible
     requisition and appears NOWHERE else on the page. After a run of grey
     mornings, green means a job exists.

     No webfont, by design - the tool must work offline and the test suite
     enforces it. IBM Plex is listed first because an IBM.com developer
     plausibly has it installed locally; Segoe UI Variable is the fallback. */
  :root{
    --field:#EEF1F4;        /* page. cool grey, deliberately not warm cream */
    --surface:#F8FAFB;
    --ink:#17212B;          /* text. genuinely blue-grey, not a tinted black */
    /* #5A6874, not the #63727F this started as: measured against
       --field that scored 4.36 and AA needs 4.5, and it is used at
       10.5px in the gutter label where the miss matters most. */
    --muted:#5A6874;
    --rule:#C7D0D9;
    --rule-soft:#DDE3E9;
    --signal:#0F6E5C;       /* ELIGIBLE ONLY */
    /* #836728, not the #8A6D2F this started as: measured 4.30 against --field
       and AA needs 4.5, and it carries the level gap at 18px/500 in the
       gutter, which is not large text by any definition. Same correction the
       --muted line above records, for the same reason. */
    --pending:#836728;      /* waiting on an eyeball */
    --stop:#A4243B;         /* a failed guard or a hard error. Nothing else. */
    --sans:'IBM Plex Sans','Segoe UI Variable Text','Segoe UI',system-ui,
           -apple-system,sans-serif;
    --mono:'IBM Plex Mono',ui-monospace,Consolas,'Cascadia Mono',monospace;
    /* The --ok / --accent / --panel aliases that used to live here are gone.
       They existed so the un-rebuilt tabs inherited the palette, and they were
       the exact mechanism by which --signal leaked onto a set API key, a
       passing guard, a fit score and a coverage bar - four places where green
       stopped meaning "a job exists". With every tab rebuilt they have no
       remaining use, and leaving them would re-open the leak. */
  }
  *{box-sizing:border-box}
  html{-webkit-text-size-adjust:100%}
  body{margin:0;background:var(--field);color:var(--ink);
       font:400 15px/1.55 var(--sans);-webkit-font-smoothing:antialiased}
  /* --mono is for numerals. It is not on .meta as a whole any more: that put
     the words "engine", "model", "via" and the model name itself in a
     typewriter face, which is exactly the label-in-mono the design rules out.
     Only the counts wear it. And td.num rather than .num, because a bare .num
     also caught <th class="num"> and set every numeric column *heading* in the
     typewriter face. */
  .gap,td.num,.n,code{font-family:var(--mono);
       font-variant-numeric:tabular-nums}

  header{display:flex;justify-content:space-between;align-items:baseline;
         gap:20px;flex-wrap:wrap;padding:20px 28px 16px;
         border-bottom:1px solid var(--rule)}
  h1{margin:0;font-size:15px;font-weight:600;letter-spacing:-.005em}
  h1 span{color:var(--muted);font-weight:400}
  .meta{font-size:12px;color:var(--muted);display:flex;gap:16px;
        flex-wrap:wrap;line-height:1.7}
  .meta b{color:var(--ink);font-weight:500}

  nav{display:flex;gap:4px;padding:0 28px;border-bottom:1px solid var(--rule);
      overflow-x:auto;scrollbar-width:none}
  nav::-webkit-scrollbar{display:none}
  nav button{background:none;border:0;border-bottom:2px solid transparent;
             color:var(--muted);padding:11px 12px;cursor:pointer;
             font:inherit;font-size:14px;white-space:nowrap}
  nav button:hover{color:var(--ink)}
  nav button.on{color:var(--ink);border-bottom-color:var(--ink);font-weight:500}

  main{padding:0 28px 64px;max-width:1160px}
  section{display:none} section.on{display:block}

  /* The hero is a sentence, not a big number in a gradient box. What a person
     wants at 08:30 is to be told whether today holds anything. */
  .verdict{padding:44px 0 36px;border-bottom:1px solid var(--rule-soft)}
  .verdict p{margin:0;font-size:clamp(1.6rem,4.2vw,2.5rem);font-weight:300;
             line-height:1.18;letter-spacing:-.02em;max-width:26ch}
  .verdict p.has{color:var(--signal)}
  .verdict .under{margin-top:14px;font-size:14px;color:var(--muted);
                  max-width:58ch;font-weight:400;letter-spacing:0}
  .verdict .under b{font-family:var(--mono);font-variant-numeric:tabular-nums;
                    color:var(--ink);font-weight:500}
  .acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:22px}
  button.act{font:inherit;font-size:13.5px;padding:7px 14px;cursor:pointer;
             border:1px solid var(--rule);background:var(--surface);
             color:var(--ink);border-radius:2px}
  button.act:hover{border-color:var(--ink)}
  button.act[disabled]{opacity:.45;cursor:default}
  button.act.primary{background:var(--ink);border-color:var(--ink);color:#fff}

  .group{margin-top:34px}
  .group > h2{margin:0 0 2px;font-size:15px;font-weight:600;
              letter-spacing:-.005em}
  .group > .note{margin:0 0 14px;font-size:13.5px;color:var(--muted);
                 max-width:64ch}

  /* Rows, not cards. No shadows, no uniform radius. The left rule carries the
     verdict; the gutter carries the measurement. */
  .req{display:grid;grid-template-columns:3.4rem 1fr auto;gap:0 18px;
       align-items:start;padding:14px 16px 14px 0;
       border-bottom:1px solid var(--rule-soft);
       border-left:2px solid var(--rule)}
  .req:first-of-type{border-top:1px solid var(--rule-soft)}
  .g-eligible .req{border-left-color:var(--signal)}
  .g-eyeball  .req{border-left-color:var(--pending)}
  .req:hover{background:var(--surface)}

  /* The gutter is the level gap - how far above you this requisition sits. A
     200-application study measured a 22% screen rate within one level and 4%
     at two or more, so distance is the most load-bearing number on the row and
     earns the structural position. */
  .gap{grid-row:span 2;justify-self:end;text-align:right;padding-left:14px;
       font-size:18px;font-weight:500;line-height:1.35;color:var(--muted)}
  .g-eligible .gap{color:var(--signal)}
  .g-eyeball  .gap{color:var(--pending)}
  .gap small{display:block;font-family:var(--sans);font-size:10.5px;
             font-weight:400;color:var(--muted)}

  .req .who{min-width:0}
  .req .co{font-weight:600;font-size:14px}
  .req .ti{font-size:15px;margin-top:1px;overflow-wrap:anywhere}
  .req .lo{font-size:13px;color:var(--muted);margin-top:3px}
  .req .why{grid-column:2;font-size:13px;color:var(--muted);margin-top:7px;
            max-width:78ch}
  .req ul{margin:4px 0 0;padding-left:16px}
  .req ul li{margin:2px 0}
  .req .side{grid-column:3;grid-row:1;display:flex;gap:6px;align-items:center;
             flex-wrap:wrap;justify-content:flex-end}
  .fit{font-family:var(--mono);font-variant-numeric:tabular-nums;
       font-size:13px;color:var(--muted)}
  a.open{font-size:13px;color:var(--ink);text-decoration:none;
          border-bottom:1px solid var(--rule)}
  a.open:hover{border-bottom-color:var(--ink)}
  button.mini{font:inherit;font-size:12.5px;background:none;cursor:pointer;
              border:1px solid var(--rule);color:var(--muted);padding:3px 9px;
              border-radius:2px}
  button.mini:hover{color:var(--ink);border-color:var(--ink)}
  .refs{grid-column:2/-1;margin:10px 0 2px;padding:12px 14px;
        background:var(--surface);border:1px solid var(--rule-soft);
        font-size:13px}
  .refs table{margin:0}
  pre.digest{font:12.5px/1.6 var(--mono);white-space:pre-wrap;margin:0;
             padding:16px;background:var(--surface);
             border:1px solid var(--rule-soft);overflow-x:auto}

  table{width:100%;border-collapse:collapse;font-size:13.5px}
  th{text-align:left;color:var(--muted);font-weight:500;font-size:13px;
     padding:8px 10px 8px 0;border-bottom:1px solid var(--rule);
     white-space:nowrap}
  td{padding:9px 10px 9px 0;border-bottom:1px solid var(--rule-soft);
     vertical-align:top}
  tr:hover td{background:var(--surface)}
  /* width:1% collapses a numeric column to its content so the text columns
     absorb the slack, instead of six equal columns spreading a count half a
     screen away from the header above it. */
  td.num,th.num{text-align:right;padding-right:14px;width:1%;
                white-space:nowrap}
  .empty{color:var(--muted);padding:18px 0}
  label{display:block;font-size:13px;color:var(--muted);margin:10px 0 4px}
  input,textarea,select{font:inherit;font-size:14px;width:100%;
    padding:7px 9px;background:var(--surface);border:1px solid var(--rule);
    color:var(--ink);border-radius:2px}
  /* Focus is the one place --signal is not the accent: a focus ring is chrome,
     and spending pine on it would put green on the page every time a field is
     clicked. --ink reads as strongly and means nothing about eligibility. */
  input:focus,textarea:focus,select:focus{outline:2px solid var(--ink);
    outline-offset:1px;border-color:var(--ink)}
  textarea{min-height:190px;resize:vertical;line-height:1.5}
  .row{display:flex;gap:14px;flex-wrap:wrap;align-items:flex-end}
  .row > *{flex:1 1 200px}
  h3{font-size:14px;font-weight:600;margin:26px 0 8px}

  :focus-visible{outline:2px solid var(--ink);outline-offset:2px}
  @media (prefers-reduced-motion:reduce){
    *{transition:none !important;animation:none !important}}
  @media (max-width:620px){
    header,nav,main{padding-left:16px;padding-right:16px}
    .verdict{padding:30px 0 26px}
    /* The gutter stops spanning rows on a narrow screen: with only two
       columns the span pushed the location line out of alignment with the
       title above it. */
    .req{grid-template-columns:2.8rem 1fr;gap:0 12px;padding-right:0}
    .gap{grid-row:auto;justify-self:start;text-align:left;padding-left:0;
         font-size:16px}
    .gap small{display:inline;margin-left:5px}
    .req .side{grid-column:1/-1;grid-row:auto;justify-content:flex-start;
               margin-top:8px}
    .req .why,.refs{grid-column:1/-1}
  }

  /* ── the other four tabs ─────────────────────────────────────────────
     Same grammar as the gate: a heading, a one-line reason the block exists,
     then rows separated by hairlines. No cards - a bordered box here would
     read as a second hierarchy competing with the requisition rows on Today,
     and none of this content is more important than those. */
  .lede{margin:22px 0 0;font-size:14.5px;color:var(--muted);max-width:74ch}
  .lede b{color:var(--ink);font-weight:500}
  .block{margin-top:34px}
  .block > h2{margin:0 0 2px;font-size:15px;font-weight:600;
              letter-spacing:-.005em}
  .block > .note{margin:0 0 12px;font-size:13.5px;color:var(--muted);
                 max-width:74ch}
  .block > .note b{color:var(--ink);font-weight:500}
  /* A requested keyword that is not on the CV is the actionable half of the
     market table, so absence is what gets the weight. Not ochre and not red:
     those two mean "waiting on an eyeball" and "a guard failed". */
  td.absent{color:var(--ink);font-weight:500}
  .split{display:grid;grid-template-columns:1fr 1fr;gap:34px}
  /* A paste box the full 1160px wide is not more usable, just longer lines. */
  .form{max-width:720px}
  .muted{color:var(--muted);font-size:13px}
  code{font-size:12.5px;background:var(--surface);padding:1px 5px;
       overflow-wrap:anywhere}

  /* An empty table is the normal state of most of this tool, so an empty state
     has to teach what will appear and how to make it appear - never apologise
     and never read as an error. */
  .none{margin:0;padding:16px 0 2px;border-top:1px solid var(--rule-soft);
        font-size:13.5px;color:var(--muted);max-width:74ch}
  .none b{color:var(--ink);font-weight:500}
  .none p{margin:0 0 8px} .none p:last-child{margin:0}

  /* Dense tables scroll sideways rather than collapsing into pseudo-cards at
     375px: a scrollbar is honest about there being more columns, where a
     restacked row silently changes what you are comparing. */
  .tw{overflow-x:auto;margin-top:2px}
  .tw.wide table{min-width:640px}
  /* A summary table stops at a readable measure. Stretched to 1160px its rate
     columns end up a hand's width from the row they describe. */
  .tw.tight{max-width:640px}
  .filters{display:flex;gap:14px;flex-wrap:wrap;align-items:flex-end;
           margin-top:18px;padding-bottom:16px;
           border-bottom:1px solid var(--rule-soft)}
  .filters label{margin:0}
  .f-q{flex:1 1 230px} .f-sel{flex:0 1 250px} .f-num{flex:0 0 92px}
  .tally{margin:14px 0 0;font-size:13px;color:var(--muted)}
  .tally b{font-family:var(--mono);font-variant-numeric:tabular-nums;
           color:var(--ink);font-weight:500}

  /* The verdict column. Pine only ever lands on the word "eligible". */
  td.v{white-space:nowrap}
  td.acts-cell{white-space:nowrap;text-align:right;padding-right:0}
  td.acts-cell a.open{margin-right:8px}
  td.v-eligible{color:var(--signal);font-weight:500}
  td.v-eyeball{color:var(--pending)}
  td.v-rejected,td.v-ungated{color:var(--muted)}

  .kv{display:grid;grid-template-columns:8.5rem 1fr;gap:9px 16px;
      font-size:13.5px;margin:0}
  .kv dt{color:var(--muted)}
  .kv dd{margin:0;overflow-wrap:anywhere}
  .log{font:12px/1.6 var(--mono);color:var(--muted);white-space:pre-wrap;
       max-height:260px;overflow:auto;background:var(--surface);
       border:1px solid var(--rule-soft);padding:10px}

  /* Guard verdicts. Six run on every tailoring pass and the useful reading is
     "which of these stopped me", so they are rows with the verdict word first,
     not pills you have to hover to decode. A pass is deliberately quiet: it is
     the expected case, it carries no colour, and it must not be pine. */
  .verdicts{margin:0;border-bottom:1px solid var(--rule-soft)}
  .guard{display:grid;grid-template-columns:5.2rem 1fr;gap:0 16px;
         padding:9px 0 9px 12px;border-top:1px solid var(--rule-soft);
         border-left:2px solid transparent}
  .guard .mark{font-size:13px;color:var(--muted)}
  .guard .gname{font-size:14px}
  .guard ul{grid-column:2;margin:5px 0 1px;padding-left:16px;font-size:13px;
            color:var(--muted)}
  .guard li{margin:2px 0;overflow-wrap:anywhere}
  .guard li b{color:var(--ink);font-weight:500}
  .guard.warn{border-left-color:var(--pending)}
  .guard.warn .mark{color:var(--pending)}
  .guard.fail{border-left-color:var(--stop)}
  .guard.fail .mark{color:var(--stop);font-weight:500}
  .headline{margin:0 0 14px;font-size:17px;font-weight:400;line-height:1.35;
            max-width:46ch;letter-spacing:-.01em}
  .headline.bad{color:var(--stop)}
  .ck{display:flex;align-items:center;gap:8px;margin:0;font-size:13px;
      color:var(--ink);flex:0 1 auto}
  .ck input{width:auto;flex:0 0 auto}
  .row button.act{flex:0 0 auto}
  #pdfWrap iframe{width:100%;height:min(72vh,860px);border:1px solid var(--rule);
                  display:block}
  @media (max-width:820px){.split{grid-template-columns:1fr;gap:0}}
</style></head><body>
<header>
  <h1>Req Radar <span>&mdash; what you can actually get</span></h1>
  <div class="meta" id="status">loading&hellip;</div>
</header>
<nav>
  <button data-tab="gate" class="on">Today</button>
  <button data-tab="jobs">All jobs</button>
  <button data-tab="tailor">Tailor</button>
  <button data-tab="pipeline">Pipeline</button>
  <button data-tab="market">Market</button>
</nav>
<main>
  <section id="gate" class="on">
    <div class="verdict">
      <p id="vLine">Reading the board&hellip;</p>
      <div class="under" id="vUnder"></div>
      <div class="acts">
        <button class="act primary" id="bScan">Scan for new postings</button>
        <button class="act" id="bDigest">Show the daily brief</button>
        <button class="act" id="bSend" disabled>Send to Telegram</button>
      </div>
      <div id="digestBox" style="display:none;margin-top:18px"></div>
    </div>
    <div id="gEligible" class="group g-eligible"></div>
    <div id="gEyeball" class="group g-eyeball"></div>
  </section>

  <section id="jobs">
    <p class="lede">The whole board, <b>including everything the gate ruled
      out</b>. Today shows only what survived; this is where you audit that
      verdict, or find a company by name. Ordered by fit, highest first.</p>
    <div class="filters">
      <label class="f-sel" for="jBucket">Verdict
        <select id="jBucket"></select></label>
      <label class="f-q" for="jQ">Company, title or location
        <input id="jQ" type="search" autocomplete="off"></label>
      <label class="f-num" for="minScore">Minimum fit
        <input type="number" id="minScore" value="0" min="0" max="100"></label>
      <button class="act" id="findBtn">Search boards again</button>
      <span class="muted" id="findState"></span>
    </div>
    <p class="tally" id="jTally">Reading the board&hellip;</p>
    <div id="boardBox"></div>
    <p class="tally" id="jMore"></p>
    <div class="block" id="findNotes" style="display:none">
      <h2>What each source returned</h2>
      <p class="note">One board failing must not abort a sweep, so every
        adapter reports for itself.</p>
      <div class="log" id="findLog"></div>
    </div>
  </section>

  <section id="tailor">
    <p class="lede">Two API calls, then <b>six guards</b>. The master resume is
      never edited: a tailored copy is written, checked and compiled, and if a
      guard blocks it the source still lands on disk.</p>
    <div class="block form">
      <h2>The job description</h2>
      <p class="note">Paste the responsibilities and requirements. Skipping the
        about-us and benefits boilerplate costs you nothing and saves tokens.</p>
      <div class="row">
        <label for="tCompany">Company<input id="tCompany"></label>
        <label for="tRole">Role<input id="tRole"></label>
      </div>
      <label for="tJd">Responsibilities and requirements</label>
      <textarea id="tJd"></textarea>
      <div class="row" style="margin-top:14px">
        <button class="act primary" id="tailorBtn">Tailor the resume</button>
        <label class="ck"><input type="checkbox" id="tSkip">
          Write the .tex only, skip the compile</label>
        <label class="ck"><input type="checkbox" id="tAllow">
          Allow claims that are not on the master</label>
        <span class="muted" id="tailorState" style="flex:1 1 100%"></span>
      </div>
    </div>
    <div class="split" id="tailorOut" style="display:none">
      <div>
        <div class="block"><div id="tailorBody"></div></div>
      </div>
      <div>
        <div class="block">
          <h2>Compiled PDF</h2>
          <p class="note">The file that would be attached, not a picture of
            one.</p>
          <div id="pdfWrap"></div>
        </div>
      </div>
    </div>
  </section>

  <section id="pipeline">
    <p class="lede">What went out, how it got there, and what came back. The
      channel column is the one worth reading: it is the difference between
      <b>6.4%</b> and <b>0.18%</b>.</p>
    <div class="block">
      <h2>Which of your channels is working</h2>
      <p class="note">Your own conversion, not a benchmark. For reference,
        measured across 38 million applications: a warm referral converts at
        6.4% application to offer, being sourced at 1.5%, and a cold apply or
        LinkedIn Easy Apply at 0.18%. That is a 36-fold spread, which is why
        this table is read weekly &mdash; a dead channel should be killed in
        week two, not week eight.</p>
      <div id="funnelBox"></div>
    </div>
    <div class="block">
      <h2>What actually rejected you</h2>
      <p class="note">How long the first reply took names the mechanism, which
        is more use than knowing you were rejected. A diagnostic, not a score.</p>
      <div id="latencyBox"></div>
    </div>
    <div class="block">
      <h2>Every application, prepared or sent</h2>
      <p class="note">A row with no sent date is a PDF on disk and nothing
        more, so it stays out of the funnel above.</p>
      <div id="appsBox"></div>
    </div>
  </section>

  <section id="market">
    <p class="lede">What the boards actually ask for, counted across every job
      description tailored against. Only possible because discovery and
      tailoring share one store.</p>
    <div class="split">
      <div>
        <div class="block">
          <h2>Most requested</h2>
          <p class="note" id="kwNote">Ordered by how many job descriptions
            named the term.</p>
          <div id="kwBox"></div>
        </div>
      </div>
      <div>
        <div class="block">
          <h2>Mean coverage by outcome</h2>
          <p class="note">Whether higher keyword coverage goes with a reply.
            This stays underpowered until there are enough applications with
            outcomes to compare, and it is reported as counts rather than a
            correlation for exactly that reason.</p>
          <div id="outBox"></div>
        </div>
      </div>
    </div>
  </section>
</main>
<script>
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"]/g,
  c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const get = async u => (await fetch(u)).json();
const post = async (u, d) => {
  const b = new FormData();
  for (const [k, v] of Object.entries(d)) b.append(k, v);
  return (await fetch(u, {method:'POST', body:b})).json();
};

document.querySelectorAll('nav button').forEach(b => b.onclick = () => {
  document.querySelectorAll('nav button').forEach(x =>
    x.classList.toggle('on', x === b));
  document.querySelectorAll('section').forEach(s =>
    s.classList.toggle('on', s.id === b.dataset.tab));
});

const num = v => Number(v || 0).toLocaleString();

async function status(){
  const s = await get('/api/status');
  $('#status').innerHTML =
    `<span>engine <b>${esc(s.engine || 'none')}</b></span>`
  + `<span>model <b>${esc(s.model)}</b> via <b>${esc(s.provider)}</b></span>`
  // A set key is the expected state and gets no colour. A missing one stops
  // the tool dead, which is what --stop is for.
  + (s.key_ok ? '<span>key <b>set</b></span>'
              : '<span>key <b style="color:var(--stop)">missing</b></span>')
  + `<span><b class="n">${num(s.jobs)}</b> requisitions</span>`
  + `<span><b class="n">${num(s.applications)}</b> applications</span>`
  + `<span><b class="n">${num(s.boards)}</b> boards</span>`;
}

// ── the board ───────────────────────────────────────────────────────────────
// 7,379 rows, 98.9% of them ruled out. What makes that usable is the gate's
// verdict on every row and a selector that states the census before you touch
// it, so the shape of the market is visible without trying each filter.
const BUCKETS = [['', 'Everything'], ['eligible', 'Eligible'],
                 ['needs_eyeball', 'Waiting on an eyeball'],
                 ['rejected', 'Ruled out'], ['ungated', 'Not gated yet']];
let jShown = 60;

// The verdict column earns its place only when the verdict varies. Filter to
// one bucket and it repeats the same word sixty times, which is the selector's
// job, so it drops out - except under "ruled out", where the interesting part
// is *which* check failed and that does vary.
function verdictHead(bucket){
  if (bucket === 'rejected') return '<th>Failed on</th>';
  return bucket ? '' : '<th>Verdict</th>';
}

function verdictCell(j, bucket){
  if (bucket === 'rejected')
    return `<td class="v v-rejected">${esc(j.ruled_out_on
      || 'another check')}</td>`;
  if (bucket) return '';
  if (j.eligibility === 'eligible')
    return '<td class="v v-eligible">eligible</td>';
  if (j.eligibility === 'needs_eyeball')
    return '<td class="v v-eyeball">waiting on an eyeball</td>';
  if (j.eligibility === 'rejected')
    return `<td class="v v-rejected">ruled out${j.ruled_out_on
      ? ' on ' + esc(j.ruled_out_on) : ''}</td>`;
  return '<td class="v v-ungated">not gated yet</td>';
}

async function board(){
  const min = $('#minScore').value || 0, q = $('#jQ').value.trim();
  const bucket = $('#jBucket').value;
  const qs = `min_score=${encodeURIComponent(min)}&q=${encodeURIComponent(q)}`;
  const [rows, c] = await Promise.all([
    get(`/api/jobs?limit=${jShown}&bucket=${encodeURIComponent(bucket)}&${qs}`),
    get(`/api/jobs/counts?${qs}`)]);

  const matched = Object.assign({'': c.matched}, c.buckets);
  $('#jBucket').innerHTML = BUCKETS.map(([value, label]) =>
    `<option value="${value}"${value === bucket ? ' selected' : ''}>`
    + `${label} (${num(matched[value])})</option>`).join('');

  $('#boardBox').innerHTML = tw(
    '<th class="num">Fit</th><th>Company</th><th>Title</th><th>Location</th>'
    + verdictHead(bucket) + '<th>Source</th><th></th>',
    rows.map(j => `<tr>
      <td class="num">${j.score == null ? '&ndash;' : Math.round(j.score)}</td>
      <td>${esc(j.company)}</td>
      <td>${esc(j.title)}</td>
      <td class="muted">${esc(j.location) || 'not stated'}</td>
      ${verdictCell(j, bucket)}
      <td class="muted">${esc(j.source)}</td>
      <td class="acts-cell">${j.url ? `<a class="open" href="${esc(j.url)}"
        target="_blank" rel="noopener">Open</a> ` : ''}<button class="mini"
        data-open="${j.id}">Tailor</button></td>
    </tr>`).join(''), 'wide');

  const total = matched[bucket];
  $('#jTally').innerHTML = total
    ? `Showing <b>${num(rows.length)}</b> of <b>${num(total)}</b> that match, `
      + `from <b>${num(c.total)}</b> fetched in total.`
    // "Nothing matches" is the wrong first phrase for zero eligible: that is
    // the ordinary state of this market, not a filter that missed.
    : (bucket === 'eligible'
       ? `Nothing has cleared the gate, out of <b>${num(c.total)}</b> fetched `
         + `in total.`
       : `Nothing matches, out of <b>${num(c.total)}</b> fetched in total.`);
  if (!total)
    // Zero eligible is the ordinary morning, not a failure, and the tab has to
    // say which of the two it is.
    $('#jMore').innerHTML = '<span class="muted">' + (bucket === 'eligible'
      ? 'Visa India had one requisition at this level out of 45 open '
      + 'engineering roles. Zero here means the gate ran and found nothing '
      + 'yet, not that it broke.'
      : 'Lower the minimum fit, clear the text box, or widen the verdict to '
      + 'everything.') + '</span>';
  else if (rows.length < total)
    $('#jMore').innerHTML = `<button class="mini" data-more="1">Show `
      + `${num(Math.min(200, total - rows.length))} more</button>`;
  else $('#jMore').innerHTML = '';
}

$('#boardBox').onclick = e => {
  const id = e.target.closest('[data-open]');
  if (id) tailorJob(Number(id.dataset.open));
};
$('#jMore').onclick = e => {
  if (e.target.closest('[data-more]')){ jShown += 200; board(); }
};
$('#jBucket').onchange = () => { jShown = 60; board(); };
$('#minScore').onchange = () => { jShown = 60; board(); };
let jTimer;
$('#jQ').oninput = () => {
  clearTimeout(jTimer);
  jTimer = setTimeout(() => { jShown = 60; board(); }, 220);
};

$('#findBtn').onclick = async () => {
  $('#findBtn').disabled = true;
  $('#findState').textContent = 'Reaching every configured board…';
  await post('/api/find', {min_score: $('#minScore').value});
  poll('find', t => {
    if (t.state === 'running') return;
    $('#findBtn').disabled = false;
    if (t.state === 'error'){
      $('#findState').innerHTML =
        `<span style="color:var(--stop)">${esc(t.error)}</span>`;
      return;
    }
    $('#findState').innerHTML = `<b class="n">${num(t.new)}</b> new, from `
      + `<b class="n">${num(t.unique)}</b> unique in `
      + `<b class="n">${num(t.found)}</b> fetched.`;
    $('#findNotes').style.display = 'block';
    $('#findLog').textContent = (t.notes || []).join('\n');
    board(); status();
  });
};

function poll(name, cb){
  const tick = async () => {
    const t = await get('/api/task/' + name);
    cb(t);
    if (t.state === 'running') setTimeout(tick, 900);
  };
  tick();
}

function tailorJob(id){
  document.querySelector('nav button[data-tab="tailor"]').click();
  runTailor({job_id: id});
}

$('#tailorBtn').onclick = () => runTailor({
  company: $('#tCompany').value, role: $('#tRole').value,
  jd_text: $('#tJd').value});

// The fabrication guard reports "new term not in master: Kubernetes". The term
// after the colon is the only part you can act on, so that is the part set in
// ink; the rest of the sentence stays muted.
const flagged = p => {
  const s = esc(p), at = s.lastIndexOf(': ');
  return at < 0 ? s : s.slice(0, at + 2) + '<b>' + s.slice(at + 2) + '</b>';
};

// One row per guard, verdict word first. Six run on every pass and the reading
// you want is "which of these stopped me", which a row of pills cannot give
// you without hovering each one. A pass carries no colour: it is the expected
// case, and it must never be pine - pine means a requisition exists.
function guardRows(list){
  return '<div class="verdicts">' + (list || []).map(g => {
    const state = g.passed ? '' : (g.blocking ? 'fail' : 'warn');
    const mark = g.passed ? 'passed' : (g.blocking ? 'blocked' : 'warned');
    const detail = (g.problems || []).concat(g.notes || []);
    return `<div class="guard ${state}">
      <div class="mark">${mark}</div>
      <div class="gname">${esc(g.name)}</div>
      ${detail.length ? '<ul>' + detail.map(p =>
        `<li>${flagged(p)}</li>`).join('') + '</ul>' : ''}
    </div>`;
  }).join('') + '</div>';
}

function tailorHeadline(t){
  const guards = t.guards || [];
  const blocked = guards.filter(g => !g.passed && g.blocking);
  const warned = guards.filter(g => !g.passed && !g.blocking);
  if (t.state === 'error')
    return '<p class="headline bad">That run stopped before the guards.</p>';
  if (blocked.length)
    return `<p class="headline bad">Blocked by the `
      + `${blocked.map(g => esc(g.name)).join(' and ')} guard`
      + `${blocked.length > 1 ? 's' : ''}.</p>`;
  if (warned.length)
    return `<p class="headline">Written, with `
      + `${warned.length === 1 ? 'one warning' : warned.length + ' warnings'} `
      + `worth reading before you send it.</p>`;
  return `<p class="headline">Written, and all `
    + `${guards.length} guards passed.</p>`;
}

async function runTailor(extra){
  const body = Object.assign({
    skip_compile: $('#tSkip').checked, allow_new_claims: $('#tAllow').checked
  }, extra);
  $('#tailorBtn').disabled = true;
  $('#tailorState').textContent =
    'Two API calls, then six guards, then the compile…';
  $('#tailorOut').style.display = 'none';
  const r = await post('/api/tailor', body);
  if (r.error) {
    $('#tailorState').textContent = r.error;
    $('#tailorBtn').disabled = false; return;
  }
  poll('tailor', t => {
    if (t.state === 'running') return;
    $('#tailorBtn').disabled = false;
    $('#tailorState').textContent = '';
    $('#tailorOut').style.display = 'grid';

    if (t.state === 'blocked' || t.state === 'error') {
      $('#pdfWrap').innerHTML = '<p class="none">The run stopped before the '
        + 'compile, so there is no PDF from it.</p>';
      $('#tailorBody').innerHTML = tailorHeadline(t)
        + (t.guards && t.guards.length ? guardRows(t.guards) : '')
        + `<div class="none">`
        + `<p>${esc(t.error)}</p>`
        + (t.tex ? `<p>The tailored source is on disk at <code>${esc(t.tex)}`
                   + `</code>, so nothing is lost.</p>` : '')
        + `<p>If every flagged claim is one you could defend in an interview, `
        + `tick <b>allow claims that are not on the master</b> and run it `
        + `again. If not, the guard is right.</p></div>`;
      return;
    }

    const missing = t.missing || [];
    $('#tailorBody').innerHTML = tailorHeadline(t) + `<dl class="kv">
      <dt>Subject</dt><dd>${esc(t.subject)}</dd>
      <dt>Keyword coverage</dt><dd><span class="n">${t.coverage ?? 0}%</span>`
      + (missing.length
         ? ` <span class="muted">of the terms the job description asked for. `
           + `Not present: ${esc(missing.join(', '))}.</span>`
         : ` <span class="muted">of the terms the job description asked `
           + `for.</span>`)
      + `</dd>
      <dt>Pages</dt><dd class="n">${t.pages ?? '–'}</dd>
      <dt>Keywords used</dt><dd class="muted">${esc(
        (t.keywords || []).join(', '))}</dd>
      <dt>What changed</dt><dd class="muted">${esc(t.changes)}</dd>
      <dt>Written to</dt><dd class="muted"><code>${esc(t.tex)}</code></dd>
      </dl>` + guardRows(t.guards);

    $('#pdfWrap').innerHTML = (t.pdf && t.application_id)
      ? `<iframe src="/api/pdf/${t.application_id}#view=FitH"
                 title="The compiled resume"></iframe>`
      : '<p class="none">The .tex was written without compiling, so there is '
        + 'no PDF. Untick <b>write the .tex only</b> to get one.</p>';
    pipeline(); status();
  });
}

const OUTCOMES = ['prepared','applied','screen','interview','offer','rejected',
                  'ghosted','withdrawn'];

// ── the pipeline ────────────────────────────────────────────────────────────
// Channel is the most decision-relevant number the tool holds and it had no UI
// at all. Spelled out rather than left as the stored slug, because "referral"
// against "cold_apply" is a 36x difference and a slug does not say so.
const CHANNEL_NAMES = {
  referral: 'Warm referral', recruiter_inbound: 'A recruiter found you',
  hiring_manager_email: 'Emailed the hiring manager',
  careers_page: 'Company careers page', cold_apply: 'Cold apply',
  job_board: 'Job board', internal: 'Internal move',
  contest: 'Contest or hackathon', unknown: 'Channel not recorded'};
const CHANNEL_SLUGS = 'referral, recruiter_inbound, hiring_manager_email, '
  + 'careers_page, cold_apply, job_board, internal, contest';

// Labelled so nobody needs a legend: the bucket name and what it implies sit in
// the same row. Under an hour is a form-answer knockout, days is a human, and
// silence is the queue.
const LATENCY_ROWS = [
  ['knockout', 'Under an hour',
   'An ATS form answer ruled you out. A field value, not the resume.'],
  ['human', 'An hour to several days', 'A person read it.'],
  ['silence', 'No reply at all', 'Filtered in the queue, unread.']];

const pct = v => v == null ? '&ndash;' : v.toFixed(1) + '%';
const tw = (head, body, cls = 'tight') =>
  `<div class="tw ${cls}"><table><thead><tr>${head}`
  + `</tr></thead><tbody>${body}</tbody></table></div>`;

async function channels(){
  const d = await get('/api/channels');

  $('#funnelBox').innerHTML = d.funnel.length
    ? tw('<th>Channel</th><th class="num">Sent</th><th class="num">Replied</th>'
       + '<th class="num">Reply rate</th><th class="num">Interviews</th>'
       + '<th class="num">Interview rate</th>',
      d.funnel.map(r => `<tr>
        <td>${esc(CHANNEL_NAMES[r.channel] || r.channel)}</td>
        <td class="num">${num(r.sent)}</td>
        <td class="num">${num(r.responded)}</td>
        <td class="num">${pct(r.reply_rate)}</td>
        <td class="num">${num(r.interviews)}</td>
        <td class="num">${pct(r.interview_rate)}</td></tr>`).join(''))
    : `<div class="none">
        <p>Nothing has been sent yet, so there is no funnel to read. Once one
        application is marked as sent, this becomes one row per channel: how
        many went out, how many drew a reply, how many reached an interview,
        and both rates.</p>
        <p>Mark one as sent with
        <code>jf apply &lt;id&gt; --mark-applied --channel referral</code>.
        The channels it accepts are
        <b>${CHANNEL_SLUGS}</b>.</p></div>`;

  $('#latencyBox').innerHTML = d.sent
    // All three buckets, including the zeros: no knockouts at all is itself a
    // finding, and a row that disappears reads as missing data.
    ? tw('<th>Time to first reply</th><th class="num">Applications</th>'
       + '<th>What that tells you</th>',
      LATENCY_ROWS.map(([key, label, meaning]) => {
        const row = d.latency.find(x => x.bucket === key) || {n: 0};
        return `<tr><td>${label}</td><td class="num">${num(row.n)}</td>
          <td class="muted">${meaning}</td></tr>`;
      }).join(''))
    : `<div class="none">
        <p>Nothing sent, so there is nothing to time. Time to first reply names
        the mechanism that rejected you: under an hour is an ATS form answer,
        days means a person read it, and silence is the queue. That turns
        &ldquo;I am being ghosted&rdquo; into &ldquo;this channel knocks me out
        on a form field&rdquo;.</p>
        <p>Record a reply with <code>jf respond &lt;app-id&gt; human</code>, or
        <code>knockout</code>, or <code>silence</code>. The bucket is derived
        from the timestamps rather than from the word you typed, so the two can
        be checked against each other.</p></div>`;
}

async function pipeline(){
  const rows = await get('/api/applications');
  // The guard column that used to live here is gone. Six grey markers on every
  // row said nothing you could act on months after the fact; guard verdicts
  // matter at the moment of tailoring, which is where they now are.
  $('#appsBox').innerHTML = rows.length
    ? tw('<th>Sent</th><th>Company</th><th>Role</th><th>Channel</th>'
       + '<th class="num">Coverage</th><th>Outcome</th><th></th>',
      rows.map(a => `<tr>
        <td class="${a.applied ? 'n' : 'muted'}">${a.applied
          ? esc(a.applied) : 'not sent'}</td>
        <td>${esc(a.company)}</td>
        <td>${a.url ? `<a class="open" href="${esc(a.url)}" target="_blank"
          rel="noopener">${esc(a.role)}</a>` : esc(a.role)}</td>
        <td class="muted">${a.channel
          ? esc(CHANNEL_NAMES[a.channel] || a.channel) : 'not recorded'}</td>
        <td class="num">${a.coverage != null ? a.coverage + '%' : '&ndash;'}</td>
        <td><select aria-label="Outcome for ${esc(a.company)}"
          onchange="setOutcome(${a.id}, this.value)">${OUTCOMES.map(o =>
            `<option${o === a.outcome ? ' selected' : ''}>${o}</option>`)
            .join('')}</select></td>
        <td>${a.pdf ? `<a class="open" href="/api/pdf/${a.id}"
          target="_blank">PDF</a>` : ''}</td></tr>`).join(''), 'wide')
    : `<div class="none">
        <p>Nothing prepared yet. <code>jf apply &lt;job-id&gt;</code> writes a
        tailored PDF and records it here; add
        <code>--mark-applied --channel &lt;name&gt;</code> when you actually
        submit it. Tailoring from this page records a prepared row too.</p>
        </div>`;
  channels();
}

async function setOutcome(id, outcome){
  await post('/api/outcome', {application_id: id, outcome});
  channels(); market();
}

// ── the market ──────────────────────────────────────────────────────────────
// Missing is the column worth reading, so absence is what carries the weight.
// Never a match percentage: no third party can compute one, so the tool reports
// the terms and stops there.
async function market(){
  const m = await get('/api/keywords');
  const absent = m.keywords.filter(k => !k.on_cv).length;
  if (m.keywords.length)
    $('#kwNote').innerHTML = `Ordered by how many job descriptions named the `
      + `term. <b class="n">${absent}</b> of the <b class="n">`
      + `${m.keywords.length}</b> most-requested are not on the CV, which is `
      + `the part worth acting on.`;

  $('#kwBox').innerHTML = m.keywords.length
    ? tw('<th class="num">Job descriptions</th><th>Keyword</th>'
       + '<th>On the CV</th>',
      m.keywords.map(k => `<tr><td class="num">${num(k.count)}</td>
        <td>${esc(k.keyword)}</td>
        <td class="${k.on_cv ? 'muted' : 'absent'}">${k.on_cv
          ? 'yes' : 'missing'}</td></tr>`).join(''))
    : `<div class="none"><p>Nothing tailored yet. Every run records the
        keywords it pulled out of that job description, and this counts them
        across all of them, so the list gets more useful the longer it runs.
        Tailor one job and it starts filling in.</p></div>`;

  $('#outBox').innerHTML = m.coverage_by_outcome.length
    ? tw('<th>Outcome</th><th class="num">Applications</th>'
       + '<th class="num">Mean coverage</th>',
      m.coverage_by_outcome.map(o => `<tr><td>${esc(o.outcome)}</td>
        <td class="num">${num(o.n)}</td>
        <td class="num">${o.avg_cov == null ? '&ndash;' : o.avg_cov + '%'}</td>
        </tr>`).join(''))
    : `<div class="none"><p>No coverage recorded against an outcome yet. This
        needs applications with outcomes on them, which is the slowest data in
        the tool to accumulate and the last thing to become readable.</p></div>`;
}


// ── the gate ────────────────────────────────────────────────────────────────
// The verdict sentence is the whole point of the first screen. Zero eligible is
// the normal case - Visa India had one requisition at this level out of 45 - so
// an empty board has to read as the instrument working, never as a failure.
function verdictLine(c){
  const n = c.eligible;
  if (!c.eligible && !c.needs_eyeball && !c.rejected)
    return ['Nothing scanned yet.', 'Run a scan and this fills in.'];
  if (n === 0)
    return ['Nothing you qualify for today.',
            `<b>${c.needs_eyeball}</b> waiting on an eyeball, and `
          + `<b>${c.rejected.toLocaleString()}</b> ruled out on level, `
          + `location or contract type.`];
  return [n === 1 ? 'One requisition you qualify for.'
                  : `${n} requisitions you qualify for.`,
          `Plus <b>${c.needs_eyeball}</b> waiting on an eyeball. `
        + `Apply early &mdash; these do not stay open.`];
}

function reqRow(r, showWhy){
  const gap = r.gap === null || r.gap === undefined
    ? '<div class="gap">&ndash;<small>level</small></div>'
    : `<div class="gap">${esc(r.gap)}<small>level</small></div>`;
  // Reasons are spelled out for eligible rows, where you need to trust the
  // verdict before spending an evening on it. They are suppressed in the
  // eyeball group: there the reasons are near-identical across every row ("no
  // years stated" every time) and the two that do vary - location and level
  // gap - are already in the row and the gutter. Repeating them 60 times is
  // redundancy dressed as information, so the shared reason is stated once in
  // the group note instead.
  const why = showWhy && r.reasons.length
    ? `<div class="why"><ul>${r.reasons.map(x =>
        `<li>${esc(x)}</li>`).join('')}</ul></div>` : '';
  const link = r.url
    ? `<a class="open" href="${esc(r.url)}" target="_blank"
          rel="noopener">Open posting</a>` : '';
  return `<div class="req" data-id="${r.id}">
    ${gap}
    <div class="who">
      <div class="co">${esc(r.company)}</div>
      <div class="ti">${esc(r.title)}</div>
      <div class="lo">${esc(r.location) || 'location not stated'}</div>
    </div>
    <div class="side">
      ${showWhy ? '' : `<span class="fit">fit ${r.fit}</span>`}
      ${link}
      <button class="mini" data-ref="${r.id}">Who can refer me</button>
      <button class="mini" data-tailor="${r.id}">Tailor</button>
    </div>
    ${why}
  </div>`;
}

function group(el, rows, heading, note, showWhy){
  if (!rows.length){ el.innerHTML = ''; return; }
  el.innerHTML = `<h2>${heading}</h2><p class="note">${note}</p>`
               + rows.map(r => reqRow(r, showWhy)).join('');
}

async function gate(){
  const d = await get('/api/gate');
  const [line, under] = verdictLine(d.counts);
  const v = $('#vLine');
  v.innerHTML = line;
  v.classList.toggle('has', d.counts.eligible > 0);
  $('#vUnder').innerHTML = under;

  group($('#gEligible'), d.eligible, 'You qualify for these',
        'Cleared the years bar, the title gap, location and contract type. '
      + 'The gutter is how many levels above you the title sits.', true);
  group($('#gEyeball'), d.needs_eyeball, 'Waiting on an eyeball',
        'These clear the title gap and the location, but the posting never '
      + 'states a years requirement, so nothing was assumed in either '
      + 'direction. Open one and judge it yourself.', false);

  document.querySelectorAll('[data-ref]').forEach(b =>
    b.onclick = () => showRefs(b));
  document.querySelectorAll('[data-tailor]').forEach(b =>
    b.onclick = () => tailorJob(Number(b.dataset.tailor)));
}

async function showRefs(btn){
  const row = btn.closest('.req');
  const existing = row.querySelector('.refs');
  if (existing){ existing.remove(); btn.textContent = 'Who can refer me'; return; }
  btn.textContent = 'Hide referrals';
  const d = await get('/api/referrals/' + btn.dataset.ref);
  const box = document.createElement('div');
  box.className = 'refs';
  if (!d.have_contacts){
    box.innerHTML = 'No contacts loaded yet. Drop a CSV in '
      + '<code>data/referrals/</code> with columns '
      + '<code>name,company,team,function,source,req_id</code>. '
      + 'It stays on this machine and never reaches the database.';
  } else if (!d.contacts.length){
    box.innerHTML = `Nobody at ${esc(d.company)} in your contacts yet.`;
  } else {
    box.innerHTML = '<table><tbody>' + d.contacts.map(c =>
      `<tr><td class="num">${Math.round(c.score)}</td>
       <td><b>${esc(c.name)}</b></td><td>${esc(c.why)}</td></tr>`).join('')
      + '</tbody></table>';
  }
  row.appendChild(box);
}

$('#bDigest').onclick = async () => {
  const box = $('#digestBox'), d = await get('/api/digest');
  box.style.display = 'block';
  box.innerHTML = '<pre class="digest">' + esc(d.text) + '</pre>';
  $('#bSend').disabled = !d.can_send;
  if (!d.can_send) $('#bSend').title =
    'Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env';
};

$('#bSend').onclick = async () => {
  $('#bSend').disabled = true;
  const r = await fetch('/api/digest/send', {method:'POST'});
  $('#bSend').textContent = r.ok ? 'Sent' : 'Send failed';
};

$('#bScan').onclick = async () => {
  const b = $('#bScan');
  b.disabled = true; b.textContent = 'Scanning…';
  await post('/api/find', {min_score: 50});
  const poll = setInterval(async () => {
    const t = await get('/api/task/find');
    if (t.state === 'done' || t.state === 'error'){
      clearInterval(poll);
      b.disabled = false; b.textContent = 'Scan for new postings';
      gate(); board();
    }
  }, 1500);
};

status(); gate(); board(); pipeline(); market();
</script></body></html>
"""
