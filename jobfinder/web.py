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

from . import compiler, config, llm, scoring, store, tailor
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
@app.get("/", response_class=HTMLResponse)
def index():
    return HTMLResponse(_PAGE)


_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Job Finder</title>
<style>
  :root{
    --bg:#0f1115; --panel:#161a21; --line:#242a34; --ink:#e6e9ef;
    --dim:#8a93a3; --accent:#1B4F72; --accent-ink:#7fb6e8;
    --ok:#3fb950; --warn:#d29922; --bad:#f85149;
    --mono:'JetBrains Mono',ui-monospace,'Cascadia Code',Consolas,monospace;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);
       font:14px/1.55 ui-sans-serif,system-ui,-apple-system,Segoe UI,sans-serif}
  header{padding:14px 20px;border-bottom:1px solid var(--line);
         display:flex;gap:18px;align-items:baseline;flex-wrap:wrap;
         position:sticky;top:0;background:var(--bg);z-index:5}
  h1{font-size:15px;margin:0;letter-spacing:.02em}
  h1 span{color:var(--accent-ink)}
  .meta{font:12px/1.4 var(--mono);color:var(--dim);display:flex;gap:14px;
        flex-wrap:wrap}
  .meta b{color:var(--ink);font-weight:500}
  nav{display:flex;gap:2px;padding:0 20px;border-bottom:1px solid var(--line)}
  nav button{background:none;border:0;border-bottom:2px solid transparent;
             color:var(--dim);padding:9px 14px;cursor:pointer;font-size:13px}
  nav button.on{color:var(--ink);border-bottom-color:var(--accent-ink)}
  main{padding:18px 20px;max-width:1400px}
  section{display:none} section.on{display:block}
  table{width:100%;border-collapse:collapse;font-size:13px}
  th{text-align:left;color:var(--dim);font-weight:500;font-size:11px;
     text-transform:uppercase;letter-spacing:.06em;padding:6px 8px;
     border-bottom:1px solid var(--line)}
  td{padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
  tr:hover td{background:#1a1f27}
  .score{font:600 13px var(--mono);text-align:right}
  .s-hi{color:var(--ok)} .s-mid{color:var(--warn)} .s-lo{color:var(--dim)}
  .num{font:12px var(--mono);color:var(--dim);text-align:right}
  button.act{background:var(--accent);color:#fff;border:0;border-radius:5px;
             padding:5px 11px;cursor:pointer;font-size:12px}
  button.act:hover{background:#255f8a}
  button.act:disabled{opacity:.45;cursor:default}
  a{color:var(--accent-ink);text-decoration:none} a:hover{text-decoration:underline}
  .row{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:14px}
  input,select,textarea{background:var(--panel);border:1px solid var(--line);
    color:var(--ink);border-radius:5px;padding:6px 9px;font-size:13px;
    font-family:inherit}
  textarea{width:100%;min-height:190px;font:12px/1.5 var(--mono);resize:vertical}
  .card{background:var(--panel);border:1px solid var(--line);border-radius:8px;
        padding:14px 16px;margin-bottom:14px}
  .card h3{margin:0 0 10px;font-size:12px;text-transform:uppercase;
           letter-spacing:.06em;color:var(--dim);font-weight:500}
  .kv{display:grid;grid-template-columns:130px 1fr;gap:5px 14px;font-size:13px}
  .kv div:nth-child(odd){color:var(--dim)}
  .pill{display:inline-block;padding:1px 7px;border-radius:10px;
        font:11px var(--mono);border:1px solid var(--line);margin:2px 3px 2px 0}
  .g-pass{color:var(--ok);border-color:#1d3d24}
  .g-warn{color:var(--warn);border-color:#3d3319}
  .g-fail{color:var(--bad);border-color:#4d1f1c}
  .log{font:12px/1.6 var(--mono);color:var(--dim);white-space:pre-wrap;
       max-height:220px;overflow:auto}
  .empty{color:var(--dim);padding:22px 0}
  .bar{height:4px;background:var(--line);border-radius:2px;overflow:hidden;
       width:70px;display:inline-block;vertical-align:middle;margin-right:7px}
  .bar i{display:block;height:100%;background:var(--accent-ink)}
  iframe{width:100%;height:78vh;border:1px solid var(--line);border-radius:8px;
         background:#fff}
  .split{display:grid;grid-template-columns:1fr 1fr;gap:14px}
  @media(max-width:1000px){.split{grid-template-columns:1fr}}
  .muted{color:var(--dim);font-size:12px}
</style></head><body>
<header>
  <h1>Job <span>Finder</span></h1>
  <div class="meta" id="status">loading…</div>
</header>
<nav>
  <button data-tab="jobs" class="on">Jobs</button>
  <button data-tab="tailor">Tailor</button>
  <button data-tab="pipeline">Pipeline</button>
  <button data-tab="market">Market</button>
</nav>
<main>
  <section id="jobs" class="on">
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

status(); jobs(); apps(); market();
</script></body></html>
"""
