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


@app.get("/api/channels")
def api_channels():
    with store.session() as conn:
        return {
            "funnel": [dict(r) for r in store.channel_funnel(conn)],
            "latency": [dict(r) for r in store.response_latency_buckets(conn)],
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


@app.get("/api/jobs")
def api_jobs(limit: int = 40, min_score: float = 55.0):
    with store.session() as conn:
        rows = store.list_jobs(conn, limit=limit, min_score=min_score)
    return [
        {"id": r["id"], "score": r["fit_score"], "company": r["company"],
         "title": r["title"], "location": r["location"], "url": r["url"],
         "source": (r["source"] or "").split(":")[0], "status": r["status"],
         "reasons": json.loads(r["fit_reasons"]) if r["fit_reasons"] else [],
         "has_description": bool((r["description"] or "").strip())}
        for r in rows
    ]


@app.get("/api/applications")
def api_applications(limit: int = 60):
    with store.session() as conn:
        rows = store.list_applications(conn, limit=limit)
    return [
        {"id": r["id"], "company": r["company"], "role": r["role"],
         "coverage": r["ats_coverage"], "pages": r["page_count"],
         "outcome": r["outcome"], "created": (r["created_at"] or "")[:10],
         "pdf": r["pdf_path"], "url": r["job_url"],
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
    --pending:#8A6D2F;      /* waiting on an eyeball */
    --stop:#A4243B;
    --sans:'IBM Plex Sans','Segoe UI Variable Text','Segoe UI',system-ui,
           -apple-system,sans-serif;
    --mono:'IBM Plex Mono',ui-monospace,Consolas,'Cascadia Mono',monospace;
    /* Aliases, so the tabs not rebuilt here inherit the new palette instead
       of falling back to unstyled defaults. */
    --bg:var(--field); --panel:var(--surface); --line:var(--rule);
    --dim:var(--muted); --accent:var(--signal); --accent-ink:var(--signal);
    --ok:var(--signal); --warn:var(--pending); --bad:var(--stop);
  }
  *{box-sizing:border-box}
  html{-webkit-text-size-adjust:100%}
  body{margin:0;background:var(--field);color:var(--ink);
       font:400 15px/1.55 var(--sans);-webkit-font-smoothing:antialiased}
  .num,.gap,td.num,.meta{font-family:var(--mono);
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
     padding:8px 10px;border-bottom:1px solid var(--rule)}
  td{padding:9px 10px;border-bottom:1px solid var(--rule-soft);
     vertical-align:top}
  tr:hover td{background:var(--surface)}
  td.num,th.num{text-align:right}
  .empty{color:var(--muted);padding:20px 10px}
  .s-hi{color:var(--signal);font-weight:500}
  .s-lo{color:var(--muted)}
  label{display:block;font-size:13px;color:var(--muted);margin:10px 0 4px}
  input,textarea,select{font:inherit;font-size:14px;width:100%;
    padding:8px 10px;background:var(--surface);border:1px solid var(--rule);
    color:var(--ink);border-radius:2px}
  input:focus,textarea:focus,select:focus{outline:2px solid var(--signal);
    outline-offset:1px;border-color:var(--signal)}
  .row{display:flex;gap:14px;flex-wrap:wrap;align-items:flex-end}
  .row > *{flex:1 1 200px}
  h3{font-size:14px;font-weight:600;margin:26px 0 8px}

  :focus-visible{outline:2px solid var(--signal);outline-offset:2px}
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

  /* ── shared with the tabs not rebuilt here ──────────────────────────── */
  .card{background:var(--surface);border:1px solid var(--rule-soft);
        border-radius:3px;padding:16px;margin-bottom:14px}
  .card h3{margin:0 0 10px;font-size:14px;font-weight:600;color:var(--ink);
           letter-spacing:-.005em}
  .split{display:grid;grid-template-columns:1fr 1fr;gap:16px}
  .muted{color:var(--muted);font-size:13px}
  .pill{display:inline-block;padding:1px 8px;border-radius:2px;font-size:12px;
        border:1px solid var(--rule);color:var(--muted)}
  .pill.ok{color:var(--signal);border-color:var(--signal)}
  .pill.bad{color:var(--stop);border-color:var(--stop)}
  .score{font:500 13.5px var(--mono);font-variant-numeric:tabular-nums;
         text-align:right}
  .bar{height:3px;background:var(--rule-soft);overflow:hidden}
  .bar i{display:block;height:100%;background:var(--signal)}
  .kv{display:grid;grid-template-columns:140px 1fr;gap:6px 14px;font-size:13.5px}
  .kv div:nth-child(odd){color:var(--muted)}
  .log{font:12px/1.6 var(--mono);color:var(--muted);white-space:pre-wrap;
       max-height:260px;overflow:auto;background:var(--field);
       border:1px solid var(--rule-soft);padding:10px}
  .s-mid{color:var(--pending)}
  @media (max-width:820px){.split{grid-template-columns:1fr}}
  /* guard verdicts on a tailor run */
  .g-pass{color:var(--signal);border-color:var(--signal)}
  .g-warn{color:var(--pending);border-color:var(--pending)}
  .g-fail{color:var(--stop);border-color:var(--stop)}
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
    <div class="row">
      <button class="act" id="findBtn">Search boards</button>
      <label class="muted">min fit
        <input type="number" id="minScore" value="55" min="0" max="100"
               style="width:64px">
      </label>
      <span class="muted" id="findState"></span>
    </div>
    <div class="card" id="findNotes" style="display:none">
      <h3>Sources</h3><div class="log" id="findLog"></div>
    </div>
    <table><thead><tr>
      <th>Fit</th><th>Company</th><th>Title</th><th>Location</th>
      <th>Source</th><th></th></tr></thead>
      <tbody id="jobRows"><tr><td colspan="6" class="empty">
        No jobs yet — run a search.</td></tr></tbody>
    </table>
  </section>

  <section id="tailor">
    <div class="split">
      <div>
        <div class="card">
          <h3>Tailor against a pasted job description</h3>
          <div class="row">
            <input id="tCompany" placeholder="Company" style="flex:1;min-width:150px">
            <input id="tRole" placeholder="Role" style="flex:1;min-width:150px">
          </div>
          <textarea id="tJd" placeholder="Paste the Responsibilities and Requirements sections. Skip About Us and benefits boilerplate — it only costs tokens."></textarea>
          <div class="row" style="margin-top:10px">
            <button class="act" id="tailorBtn">Tailor</button>
            <label class="muted"><input type="checkbox" id="tSkip"> .tex only</label>
            <label class="muted"><input type="checkbox" id="tAllow">
              allow new claims</label>
            <span class="muted" id="tailorState"></span>
          </div>
        </div>
        <div class="card" id="tailorOut" style="display:none">
          <h3>Result</h3><div id="tailorBody"></div>
        </div>
      </div>
      <div>
        <div class="card"><h3>Preview</h3>
          <div id="pdfWrap"><div class="empty">
            The compiled PDF appears here.</div></div>
        </div>
      </div>
    </div>
  </section>

  <section id="pipeline">
    <table><thead><tr>
      <th>Date</th><th>Company</th><th>Role</th><th>Coverage</th><th>Pg</th>
      <th>Guards</th><th>Outcome</th><th></th></tr></thead>
      <tbody id="appRows"><tr><td colspan="8" class="empty">
        Nothing sent yet.</td></tr></tbody>
    </table>
  </section>

  <section id="market">
    <p class="muted">What the boards actually ask for, across every job
      description tailored against. Only possible because discovery and
      tailoring share one store.</p>
    <div class="split">
      <div class="card"><h3>Most requested</h3>
        <table><thead><tr><th>JDs</th><th>Keyword</th><th>On CV</th></tr>
          </thead><tbody id="kwRows"></tbody></table>
      </div>
      <div class="card"><h3>Mean coverage by outcome</h3>
        <table><thead><tr><th>Outcome</th><th>N</th><th>Avg</th></tr></thead>
          <tbody id="outRows"></tbody></table>
        <p class="muted" style="margin-top:10px">With enough applications this
          answers whether higher keyword coverage correlates with replies.</p>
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

async function status(){
  const s = await get('/api/status');
  $('#status').innerHTML =
    `<span>engine <b>${esc(s.engine || 'none')}</b></span>`
  + `<span>model <b>${esc(s.model)}</b> via <b>${esc(s.provider)}</b></span>`
  + `<span>key <b style="color:${s.key_ok ? 'var(--ok)' : 'var(--bad)'}">`
  + `${s.key_ok ? 'set' : 'missing'}</b></span>`
  + `<span><b>${s.jobs}</b> jobs</span><span><b>${s.applications}</b> apps</span>`
  + `<span><b>${s.boards}</b> boards</span>`;
}

const scoreClass = v => v >= 75 ? 's-hi' : v >= 55 ? 's-mid' : 's-lo';

async function jobs(){
  const min = $('#minScore').value || 0;
  const rows = await get(`/api/jobs?limit=60&min_score=${min}`);
  $('#jobRows').innerHTML = rows.length ? rows.map(j => `
    <tr title="${esc((j.reasons || []).join(' · '))}">
      <td class="score ${scoreClass(j.score)}">${j.score ?? '–'}</td>
      <td>${esc(j.company)}</td>
      <td>${j.url ? `<a href="${esc(j.url)}" target="_blank" rel="noopener">
        ${esc(j.title)}</a>` : esc(j.title)}</td>
      <td class="muted">${esc(j.location)}</td>
      <td class="muted">${esc(j.source)}</td>
      <td><button class="act" onclick="tailorJob(${j.id})">Tailor</button></td>
    </tr>`).join('')
    : '<tr><td colspan="6" class="empty">Nothing at that fit threshold.</td></tr>';
}

$('#minScore').onchange = jobs;

$('#findBtn').onclick = async () => {
  $('#findBtn').disabled = true;
  $('#findState').textContent = 'searching boards…';
  await post('/api/find', {min_score: $('#minScore').value});
  poll('find', t => {
    if (t.state === 'running') { $('#findState').textContent = 'searching…'; return; }
    $('#findBtn').disabled = false;
    if (t.state === 'error') { $('#findState').textContent = 'error: ' + t.error; return; }
    $('#findState').textContent =
      `${t.found} fetched · ${t.unique} unique · ${t.new} new`;
    $('#findNotes').style.display = 'block';
    $('#findLog').textContent = (t.notes || []).join('\n');
    jobs(); status();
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

async function runTailor(extra){
  const body = Object.assign({
    skip_compile: $('#tSkip').checked, allow_new_claims: $('#tAllow').checked
  }, extra);
  $('#tailorBtn').disabled = true;
  $('#tailorState').textContent = 'two API calls, guards, compile…';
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
    $('#tailorOut').style.display = 'block';
    if (t.state === 'blocked' || t.state === 'error') {
      const flagged = (t.guards || []).filter(g => !g.passed).map(g =>
        `<div class="pill ${g.blocking ? 'g-fail' : 'g-warn'}">${esc(g.name)}</div>`
        + `<ul class="muted" style="margin:4px 0 10px 18px">`
        + (g.problems || []).map(p => `<li>${esc(p)}</li>`).join('')
        + `</ul>`).join('');
      $('#tailorBody').innerHTML =
        `<div class="pill g-fail">${esc(t.state)}</div>${flagged}`
        + `<div class="log">${esc(t.error)}</div>`
        + (t.tex ? `<p class="muted">The tailored source is kept at `
                   + `${esc(t.tex)} — nothing is lost.</p>` : '')
        + `<p class="muted">If every flagged claim is one you can defend, tick `
        + `"allow new claims" and run again.</p>`;
      return;
    }
    const guards = (t.guards || []).map(g => {
      const cls = g.passed ? 'g-pass' : (g.blocking ? 'g-fail' : 'g-warn');
      const mark = g.passed ? 'pass' : (g.blocking ? 'fail' : 'warn');
      return `<span class="pill ${cls}" title="${esc(
        (g.problems || []).concat(g.notes || []).join(' · '))}">`
        + `${esc(g.name)} ${mark}</span>`;
    }).join('');
    const cov = t.coverage ?? 0;
    $('#tailorBody').innerHTML = `<div class="kv">
      <div>Subject</div><div>${esc(t.subject)}</div>
      <div>ATS coverage</div><div><span class="bar"><i style="width:${cov}%">
        </i></span>${cov}%${(t.missing || []).length
          ? ` <span class="muted">missing: ${esc(t.missing.join(', '))}</span>`
          : ''}</div>
      <div>Pages</div><div>${t.pages ?? '–'}</div>
      <div>Guards</div><div>${guards}</div>
      <div>Keywords</div><div class="muted">${esc((t.keywords||[]).join(', '))}</div>
      <div>Changes</div><div class="muted">${esc(t.changes)}</div>
      <div>Files</div><div class="muted">${esc(t.tex)}</div></div>`;
    if (t.pdf && t.application_id) {
      $('#pdfWrap').innerHTML =
        `<iframe src="/api/pdf/${t.application_id}#view=FitH"></iframe>`;
    }
    apps(); status();
  });
}

const OUTCOMES = ['prepared','applied','screen','interview','offer','rejected',
                  'ghosted','withdrawn'];

async function apps(){
  const rows = await get('/api/applications');
  $('#appRows').innerHTML = rows.length ? rows.map(a => {
    const guards = (a.guards || []).map(g =>
      `<span class="pill ${g.passed ? 'g-pass'
        : (g.blocking ? 'g-fail' : 'g-warn')}">${esc(g.name)}</span>`).join('');
    const opts = OUTCOMES.map(o =>
      `<option ${o === a.outcome ? 'selected' : ''}>${o}</option>`).join('');
    return `<tr>
      <td class="muted">${esc(a.created)}</td>
      <td>${esc(a.company)}</td>
      <td>${a.url ? `<a href="${esc(a.url)}" target="_blank" rel="noopener">
        ${esc(a.role)}</a>` : esc(a.role)}</td>
      <td class="num">${a.coverage != null ? a.coverage + '%' : '–'}</td>
      <td class="num">${a.pages ?? '–'}</td>
      <td>${guards}</td>
      <td><select onchange="setOutcome(${a.id}, this.value)">${opts}</select></td>
      <td>${a.pdf ? `<a href="/api/pdf/${a.id}" target="_blank">PDF</a>` : ''}</td>
    </tr>`;
  }).join('') : '<tr><td colspan="8" class="empty">Nothing sent yet.</td></tr>';
}

async function setOutcome(id, outcome){
  await post('/api/outcome', {application_id: id, outcome});
  market();
}

async function market(){
  const m = await get('/api/keywords');
  $('#kwRows').innerHTML = m.keywords.map(k =>
    `<tr><td class="num">${k.count}</td><td>${esc(k.keyword)}</td>
     <td class="${k.on_cv ? 's-hi' : 's-lo'}">${k.on_cv ? 'yes' : '–'}</td>
     </tr>`).join('')
    || '<tr><td colspan="3" class="empty">Tailor something first.</td></tr>';
  $('#outRows').innerHTML = m.coverage_by_outcome.map(o =>
    `<tr><td>${esc(o.outcome)}</td><td class="num">${o.n}</td>
     <td class="num">${o.avg_cov ?? '–'}%</td></tr>`).join('')
    || '<tr><td colspan="3" class="empty">No data yet.</td></tr>';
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
      gate(); jobs();
    }
  }, 1500);
};

status(); gate(); jobs(); apps(); market();
</script></body></html>
"""
