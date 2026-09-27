#!/usr/bin/env python3
"""jf — Job Finder: discover jobs and produce tailored, ATS-ready resumes.

  jf doctor                        check the environment
  jf find                          search configured sources, score, store
  jf tailor --jd jds/x.txt ...     tailor + compile + inject metadata
  jf apply <job-id>                tailor a stored job and mark it applied
  jf batch --jobs jobs.json        many companies in one run
  jf pipeline                      what was sent where, and what came back
  jf serve                         local web UI
  jf ica-models / jf ica-probe     ICA gateway checks
  jf boards                        probe configured ATS board tokens
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# The Windows console defaults to cp1252, which raises on any non-Latin-1
# character. Job descriptions and company names ("L'Oréal") routinely contain
# them, so force UTF-8 and degrade rather than crash.
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

from jobfinder import (compiler, config, guards, llm, report,  # noqa: E402
                       scoring, store, tailor)
from jobfinder.discover import manual, run_sources  # noqa: E402
from jobfinder.profile import load_profile  # noqa: E402


# ── doctor ───────────────────────────────────────────────────────────────────
def cmd_doctor(args) -> int:
    print()
    report.hr("=")
    print("  JOB FINDER - ENVIRONMENT CHECK")
    report.hr("=")
    problems: list[str] = []

    print(f"  python        {sys.version.split()[0]}")

    print("\n  dependencies")
    for package, needed_for in (
        ("anthropic", "Anthropic provider"),
        ("pypdf", "PDF metadata and page count"),
        ("requests", "job sources, Groq/OpenAI/ICA providers"),
        ("dotenv", ".env loading"),
        ("yaml", "profile.yml import"),
    ):
        try:
            __import__(package)
            print(f"    ok    {package}")
        except ImportError:
            print(f"    MISS  {package}  (needed for {needed_for})")
            problems.append(f"pip install -r requirements.txt  # {package}")

    print("\n  llm providers")
    for name in config.PROVIDERS:
        ok, message = llm.check_key(name)
        marker = "ok  " if ok else "--  "
        default = "  <- default" if name == config.DEFAULT_PROVIDER else ""
        print(f"    {marker}  {name:<10} {message}{default}")
    ok_default, message_default = llm.check_key(config.DEFAULT_PROVIDER)
    if not ok_default:
        problems.append(f"default provider {config.DEFAULT_PROVIDER}: "
                        f"{message_default}")
    elif args.ping:
        # check_key() only confirms a key is *present* and plausibly shaped. It
        # cannot see an expired one — ICA developer keys do expire, so a setup
        # that worked last month fails with the wiring completely intact. This
        # spends one ~16-token call to find out for certain.
        print(f"    ..    pinging {config.DEFAULT_PROVIDER} "
              f"(one tiny live call)...")
        try:
            llm.call_llm("Reply with the single word OK.", "Say OK.",
                         max_tokens=16, retries=1)
            print("    ok    credential works")
        except llm.LLMError as exc:
            first = str(exc).splitlines()
            detail = next((ln for ln in first if "error" in ln.lower()),
                          first[0] if first else "")
            print(f"    FAIL  {detail.strip()[:110]}")
            problems.append(
                f"{config.DEFAULT_PROVIDER} credential is present but the "
                f"provider rejected it — regenerate the key")
    else:
        print("    ..    add --ping to verify the key with one live call "
              "(catches expired keys)")

    print("\n  latex engine")
    engine = compiler.find_engine()
    if engine:
        print(f"    ok    {engine.label}")
        if engine.first_run:
            print("          first run will download the TeX package bundle")
    else:
        print("    MISS  no pdflatex or tectonic found")
        if args.install_engine:
            try:
                engine = compiler.provision_tectonic(consent=True)
                print(f"    ok    {engine.label}")
            except Exception as exc:  # noqa: BLE001
                print(f"    FAIL  {exc}")
                problems.append("LaTeX engine could not be installed")
        else:
            print("          run `python jf.py doctor --install-engine` to fetch")
            print("          tectonic, or use --skip-compile and Overleaf")
            problems.append("no LaTeX engine (or always pass --skip-compile)")

    print("\n  master resume")
    profile = None
    try:
        profile = load_profile(args.resume, args.author)
        tex = profile.master_tex
        budgets = profile.section_budgets
        print(f"    ok    {profile.master_tex_path}")
        print(f"          {len(tex)} chars, {len(budgets)} sections, "
              f"{len(profile.skills)} skills")
        for name, budget in budgets.items():
            print(f"          {name:<42} {budget:>5} chars")
        unbalanced = guards.latex.unbalanced_environments(tex)
        if unbalanced:
            print(f"    FAIL  unbalanced LaTeX: {unbalanced}")
            problems.append("master resume has unbalanced environments")
    except Exception as exc:  # noqa: BLE001
        print(f"    FAIL  {exc}")
        problems.append(str(exc))

    print("\n  other masters available")
    for path in sorted(config.MASTER_DIR.glob("*.tex")):
        print(f"    --    {path.name}")

    print("\n  profile sources")
    if profile:
        for source in profile.sources:
            print(f"    ok    {source}")
        if not profile.sources:
            print("    --    none found; using built-in defaults")

    print("\n  storage")
    try:
        with store.session() as conn:
            jobs = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
            apps = conn.execute(
                "SELECT COUNT(*) FROM applications").fetchone()[0]
        print(f"    ok    {config.DB_PATH}  ({jobs} jobs, {apps} applications)")
    except Exception as exc:  # noqa: BLE001
        print(f"    FAIL  {exc}")
        problems.append(f"database unusable: {exc}")

    print("\n  job sources")
    from jobfinder.discover import adzuna
    print(f"    {'ok  ' if adzuna.configured() else '--  '}  adzuna "
          f"({'configured' if adzuna.configured() else 'ADZUNA_APP_ID/KEY not set'})")
    for label, tokens in (("greenhouse", config.GREENHOUSE_BOARDS),
                          ("lever", config.LEVER_BOARDS),
                          ("ashby", config.ASHBY_BOARDS),
                          ("rss", config.RSS_FEEDS)):
        print(f"    {'ok  ' if tokens else '--  '}  {label} "
              f"({len(tokens)} configured)")

    report.hr("=")
    if problems:
        print(f"  {len(problems)} thing(s) need attention:")
        for problem in problems:
            print(f"    - {problem}")
        report.hr("=")
        print()
        return 1
    print("  all checks passed")
    report.hr("=")
    print()
    return 0


# ── tailor ───────────────────────────────────────────────────────────────────
def _run_tailor(profile, jd, company, role, args) -> tailor.TailorResult:
    return tailor.run(
        profile, jd, company, role,
        output_dir=args.output,
        provider=args.provider,
        skip_compile=args.skip_compile,
        allow_new_claims=args.allow_new_claims,
        install_engine=getattr(args, "install_engine", False),
    )


def _persist(result, job_id=None, outcome="prepared") -> int:
    with store.session() as conn:
        return store.record_application(
            conn, job_id=job_id, company=result.company, role=result.role,
            pdf_path=result.pdf_path, tex_path=result.tex_path,
            subject=result.subject, keywords=result.keywords,
            ats_coverage=result.coverage, page_count=result.page_count,
            guard_report=result.guard_report, provider=result.provider,
            model=result.model, input_tokens=result.input_tokens,
            output_tokens=result.output_tokens, outcome=outcome,
        )


def _card(profile, result) -> None:
    report.summary_card(
        author=profile.author, company=result.company, role=result.role,
        subject=result.subject, keywords=result.keywords,
        changes=result.changes_summary, pdf_path=result.pdf_path,
        tex_path=result.tex_path, meta_path=result.meta_path,
        coverage=result.coverage, missing_keywords=result.missing_keywords,
        guard_results=result.guard_results, provider=result.provider,
        model=result.model,
        tokens=(result.input_tokens, result.output_tokens),
    )


def cmd_tailor(args) -> int:
    profile = load_profile(args.resume, args.author)
    jd = manual.read_jd(args.jd, args.jd_text, args.jd_url)
    print(f"\n> Tailoring for {args.role} at {args.company}")
    print(f"  JD: {len(jd)} chars (~{llm.estimate_tokens(jd)} tokens)")

    try:
        result = _run_tailor(profile, jd, args.company, args.role, args)
    except tailor.TailorAborted as exc:
        print(f"\n  ABORTED: {exc}\n")
        return 2
    except compiler.CompileError as exc:
        print(f"\n  COMPILE FAILED: {exc}\n")
        if exc.log_tail:
            print("  last log lines:")
            for line in exc.log_tail.splitlines()[-25:]:
                print(f"    {line}")
        print()
        return 3

    _persist(result)
    _card(profile, result)
    return 0


# ── find ─────────────────────────────────────────────────────────────────────
def cmd_find(args) -> int:
    profile = load_profile(args.resume, args.author)
    print(f"\n> Searching for {len(profile.target_titles)} target titles "
          f"near {', '.join(profile.locations[:3])}")

    postings, notes = run_sources(profile, config)
    for note in notes:
        print(f"  {note}")

    postings = [p for p in postings if p.title and p.company]
    for posting in postings:
        posting.fit_score, posting.fit_reasons = scoring.fit_score(
            posting, profile)

    from jobfinder.discover.base import dedupe
    deduped = dedupe(postings)
    deduped.sort(key=lambda p: -(p.fit_score or 0))

    print(f"\n  {len(postings)} fetched, {len(deduped)} unique after dedup")

    new_count = 0
    with store.session() as conn:
        for posting in deduped:
            _, is_new = store.upsert_job(conn, posting)
            new_count += int(is_new)
    print(f"  {new_count} new, {len(deduped) - new_count} already known\n")

    shown = [p for p in deduped if (p.fit_score or 0) >= args.min_score]
    shown = shown[: args.limit]
    if not shown:
        print(f"  nothing scored at or above {args.min_score}\n")
        return 0

    with store.session() as conn:
        rows = []
        for posting in shown:
            record = conn.execute(
                "SELECT id, status FROM jobs WHERE fingerprint = ?",
                (posting.fingerprint,)).fetchone()
            rows.append({
                "id": record["id"] if record else "-",
                "score": f"{posting.fit_score:.0f}",
                "company": posting.company,
                "title": posting.title,
                "loc": posting.location,
                "src": posting.source.split(":")[0],
            })
    report.table(rows, [("id", "ID", 5), ("score", "FIT", 4),
                        ("company", "COMPANY", 20), ("title", "TITLE", 0),
                        ("loc", "LOCATION", 16), ("src", "SOURCE", 10)])
    print("  next: python jf.py apply <ID>\n")
    return 0


# ── apply ────────────────────────────────────────────────────────────────────
def cmd_apply(args) -> int:
    profile = load_profile(args.resume, args.author)
    with store.session() as conn:
        job = store.get_job(conn, args.job_id)
    if job is None:
        print(f"\n  No job with id {args.job_id}. Run `jf find` first.\n")
        return 1

    jd = job["description"] or ""
    if len(jd) < 400 and job["url"]:
        print(f"  stored description is only {len(jd)} chars; re-fetching "
              f"{job['url']}")
        try:
            jd = manual.jd_from_url(job["url"])
            with store.session() as conn:
                conn.execute("UPDATE jobs SET description = ? WHERE id = ?",
                             (jd, args.job_id))
        except Exception as exc:  # noqa: BLE001
            print(f"  could not re-fetch: {exc}")
    if len(jd) < 200:
        print(f"\n  Not enough job description text to tailor against "
              f"({len(jd)} chars). Open {job['url']} , copy the "
              f"Responsibilities and Requirements into a file, then:\n"
              f"    python jf.py tailor --jd <file> --company "
              f"{job['company']!r} --role {job['title']!r}\n")
        return 1

    company = args.company or job["company"]
    role = args.role or job["title"]
    print(f"\n> Tailoring for {role} at {company}  (job {args.job_id})")

    try:
        result = _run_tailor(profile, jd, company, role, args)
    except tailor.TailorAborted as exc:
        print(f"\n  ABORTED: {exc}\n")
        return 2
    except compiler.CompileError as exc:
        print(f"\n  COMPILE FAILED: {exc}\n")
        return 3

    _persist(result, job_id=args.job_id,
             outcome="applied" if args.mark_applied else "prepared")
    with store.session() as conn:
        store.set_job_status(conn, args.job_id,
                             "applied" if args.mark_applied else "prepared")

    _card(profile, result)
    if job["url"]:
        print(f"  Apply at: {job['url']}\n")
    return 0


# ── batch ────────────────────────────────────────────────────────────────────
def cmd_batch(args) -> int:
    profile = load_profile(args.resume, args.author)
    targets: list[dict] = []

    if args.jobs:
        targets = json.loads(Path(args.jobs).read_text(encoding="utf-8"))
    elif args.top:
        with store.session() as conn:
            for row in store.list_jobs(conn, limit=args.top,
                                       min_score=args.min_score):
                targets.append({"company": row["company"], "role": row["title"],
                                "job_id": row["id"],
                                "description": row["description"]})
    else:
        print("\n  Provide --jobs jobs.json or --top N\n")
        return 1

    print(f"\n> Batch: {len(targets)} target(s)\n")
    rows = []
    for index, target in enumerate(targets, 1):
        company = target.get("company", "?")
        role = target.get("role", "?")
        print(f"  --- [{index}/{len(targets)}] {company} / {role}")
        try:
            jd = target.get("description") or manual.read_jd(
                target.get("jd"), target.get("jd_text"), target.get("jd_url"))
            result = _run_tailor(profile, jd, company, role, args)
            _persist(result, job_id=target.get("job_id"))
            rows.append({"company": company, "role": role,
                         "kw": len(result.keywords),
                         "cov": f"{result.coverage}%" if result.coverage
                                is not None else "-",
                         "pages": result.page_count or "-",
                         "out": Path(result.pdf_path or result.tex_path).name})
        except Exception as exc:  # noqa: BLE001 - one failure must not stop all
            print(f"      FAILED: {type(exc).__name__}: {exc}")
            rows.append({"company": company, "role": role, "kw": "-",
                         "cov": "-", "pages": "-",
                         "out": f"FAILED: {type(exc).__name__}"})

    print()
    report.hr("=")
    print("  BATCH SUMMARY")
    report.hr("=")
    report.table(rows, [("company", "COMPANY", 18), ("role", "ROLE", 22),
                        ("kw", "KW", 4), ("cov", "COV", 6),
                        ("pages", "PG", 3), ("out", "OUTPUT", 0)])
    return 0


# ── pipeline ─────────────────────────────────────────────────────────────────
def cmd_pipeline(args) -> int:
    with store.session() as conn:
        if args.set_outcome:
            application_id, outcome = args.set_outcome
            store.set_outcome(conn, int(application_id), outcome)
            print(f"\n  application {application_id} -> {outcome}\n")
            return 0

        if args.keywords:
            print("\n  What the target market actually asks for")
            report.hr()
            frequency = store.keyword_frequency(conn, limit=args.limit)
            if not frequency:
                print("  (no keywords stored yet — run `jf tailor` first)\n")
                return 0
            have = " ".join(load_profile(args.resume, args.author).skills).lower()
            report.table(
                [{"kw": keyword, "n": count,
                  "have": "yes" if keyword in have else "-"}
                 for keyword, count in frequency],
                [("n", "JDS", 4), ("kw", "KEYWORD", 0), ("have", "ON CV", 6)])
            return 0

        applications = store.list_applications(conn, limit=args.limit)
        if not applications:
            print("\n  no applications recorded yet\n")
            return 0
        print("\n  Applications")
        report.hr()
        report.table(
            [{"id": a["id"], "company": a["company"], "role": a["role"],
              "cov": f"{a['ats_coverage']}%" if a["ats_coverage"] is not None
                     else "-",
              "pg": a["page_count"] or "-", "outcome": a["outcome"],
              "when": (a["created_at"] or "")[:10]}
             for a in applications],
            [("id", "ID", 4), ("when", "DATE", 10), ("company", "COMPANY", 18),
             ("role", "ROLE", 0), ("cov", "COV", 6), ("pg", "PG", 3),
             ("outcome", "OUTCOME", 10)])

        breakdown = store.coverage_by_outcome(conn)
        if len(breakdown) > 1:
            print("  Mean keyword coverage by outcome")
            report.table([dict(row) for row in breakdown],
                         [("outcome", "OUTCOME", 12), ("n", "N", 4),
                          ("avg_cov", "AVG COVERAGE", 0)])
        print(f"  set an outcome: python jf.py pipeline --set-outcome <id> "
              f"<{'|'.join(store.OUTCOMES)}>\n")
    return 0


# ── serve ────────────────────────────────────────────────────────────────────
def cmd_serve(args) -> int:
    """Local web UI over the same core the CLI uses."""
    try:
        import uvicorn
    except ImportError:
        print("\n  uvicorn is not installed. Run:")
        print("    .venv/Scripts/python.exe -m pip install -r requirements.txt\n")
        return 1

    from jobfinder.web import app

    print()
    report.hr("=")
    print(f"  JOB FINDER — http://{args.host}:{args.port}")
    report.hr("=")
    print("  Every route calls the same functions as the CLI; the UI is a skin.")
    print("  Ctrl-C to stop.")
    report.hr("=")
    print()
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")
    return 0


# ── ICA ──────────────────────────────────────────────────────────────────────
def cmd_ica_models(args) -> int:
    """List what the ICA gateway offers, and check the configured model."""
    _, spec = llm.resolve_provider("ica")
    namespace = args.namespace or config.ICA_NAMESPACE
    print()
    report.hr("=")
    print(f"  ICA MODELS — namespace '{namespace}'")
    report.hr("=")
    print(f"  {llm.ica_list_url(spec['base_url'], namespace)}")
    print("  (listing endpoints on this gateway can take up to a minute)")
    report.hr()

    try:
        items = llm.list_ica_models(namespace)
    except llm.LLMError as exc:
        print(f"\n  {exc}\n")
        return 1

    ids = [str(item.get("id") or item.get("name") or "") for item in items]
    shown = ([i for i in ids if args.grep.lower() in i.lower()]
             if args.grep else ids)
    for model_id in sorted(shown):
        marker = " <- configured" if model_id == spec["model"] else ""
        print(f"    {model_id}{marker}")
    print(f"\n  {len(ids)} available"
          + (f", {len(shown)} matching {args.grep!r}" if args.grep else ""))

    report.hr("=")
    if spec["model"] in ids:
        print(f"  ICA_MODEL={spec['model']} is valid on this gateway")
        code = 0
    else:
        print(f"  ICA_MODEL={spec['model']} is NOT in the list above.")
        close = [i for i in ids if spec["model"].split("-")[0] in i]
        if close:
            print(f"  Closest available: {', '.join(sorted(close))}")
        code = 1
    report.hr("=")
    print()
    return code


def cmd_ica_probe(args) -> int:
    """Discover the ICA gateway's wire format and print the .env lines."""
    _, spec = llm.resolve_provider("ica")
    print()
    report.hr("=")
    print("  ICA GATEWAY PROBE")
    report.hr("=")
    print(f"  base   {spec['base_url']}")
    print(f"  model  {spec['model']}")
    print("  This sends a few tiny 'Say OK' requests to find the invoke path,")
    print("  auth header and body shape. No resume data is sent.")
    report.hr()

    try:
        found = llm.probe_ica(verbose=True)
    except llm.LLMError as exc:
        print(f"\n  {exc}\n")
        return 1

    report.hr("=")
    if not found:
        print("  Could not determine the wire format.")
        print("  If every attempt reported an invalid or expired credential,")
        print("  regenerate the key: ICA UI -> Settings -> API Keys -> ICA APIs.")
        report.hr("=")
        print()
        return 1

    print("  Working combination found. Add these to .env:\n")
    for key, value in found.items():
        print(f"    {key}={value}")
    report.hr("=")
    print()
    return 0


# ── boards ───────────────────────────────────────────────────────────────────
def cmd_boards(args) -> int:
    from jobfinder.discover import ats_boards

    specs = [("greenhouse", t) for t in config.GREENHOUSE_BOARDS]
    specs += [("lever", t) for t in config.LEVER_BOARDS]
    specs += [("ashby", t) for t in config.ASHBY_BOARDS]
    if args.token:
        specs = [(args.kind, args.token)]

    if not specs:
        print("\n  No boards configured. Add tokens to GREENHOUSE_BOARDS, "
              "LEVER_BOARDS or ASHBY_BOARDS in jobfinder/config.py, or probe "
              "one directly:\n    python jf.py boards --kind greenhouse "
              "--token stripe\n")
        return 1

    print()
    rows = []
    for kind, token in specs:
        ok, message = ats_boards.probe(kind, token)
        rows.append({"kind": kind, "token": token,
                     "status": "ok" if ok else "FAIL", "detail": message})
    report.table(rows, [("status", "STATUS", 6), ("kind", "BOARD", 11),
                        ("token", "TOKEN", 20), ("detail", "DETAIL", 0)])
    return 0


# ── argument parsing ─────────────────────────────────────────────────────────
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jf", description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    subparsers = parser.add_subparsers(dest="command", required=True)

    def add_common(sub):
        sub.add_argument("--resume", help="path to the master .tex "
                         f"(default: {config.DEFAULT_MASTER_TEX})")
        sub.add_argument("--author", help=f"default: {config.DEFAULT_AUTHOR}")

    def add_tailoring(sub):
        add_common(sub)
        sub.add_argument("--output", default=config.DEFAULT_OUTPUT)
        sub.add_argument("--provider", choices=sorted(config.PROVIDERS),
                         help=f"default: {config.DEFAULT_PROVIDER}")
        sub.add_argument("--skip-compile", action="store_true",
                         help="write the .tex only; compile on Overleaf")
        sub.add_argument("--allow-new-claims", action="store_true",
                         help="proceed despite the fabrication guard. Only if "
                              "you can defend every flagged claim.")
        sub.add_argument("--install-engine", action="store_true",
                         help="download tectonic if no engine is present")

    doctor = subparsers.add_parser("doctor", help="check the environment")
    add_common(doctor)
    doctor.add_argument("--install-engine", action="store_true")
    doctor.add_argument("--ping", action="store_true",
                        help="spend one tiny live call to prove the API key "
                             "actually works (catches expired keys)")
    doctor.set_defaults(func=cmd_doctor)

    tailor_cmd = subparsers.add_parser("tailor", help="tailor against one JD")
    add_tailoring(tailor_cmd)
    tailor_cmd.add_argument("--jd", help="path to a job description file")
    tailor_cmd.add_argument("--jd-text", help="job description inline")
    tailor_cmd.add_argument("--jd-url", help="URL to scrape the JD from")
    tailor_cmd.add_argument("--company", required=True)
    tailor_cmd.add_argument("--role", required=True)
    tailor_cmd.set_defaults(func=cmd_tailor)

    find = subparsers.add_parser("find", help="search sources and store results")
    add_common(find)
    find.add_argument("--limit", type=int, default=30)
    find.add_argument("--min-score", type=float, default=50.0)
    find.set_defaults(func=cmd_find)

    apply_cmd = subparsers.add_parser("apply", help="tailor a stored job")
    add_tailoring(apply_cmd)
    apply_cmd.add_argument("job_id", type=int)
    apply_cmd.add_argument("--company", help="override the stored company")
    apply_cmd.add_argument("--role", help="override the stored title")
    apply_cmd.add_argument("--mark-applied", action="store_true",
                           help="record it as applied, not just prepared")
    apply_cmd.set_defaults(func=cmd_apply)

    batch = subparsers.add_parser("batch", help="tailor for many targets")
    add_tailoring(batch)
    batch.add_argument("--jobs", help="jobs.json with company/role/jd entries")
    batch.add_argument("--top", type=int, help="take the top N stored jobs")
    batch.add_argument("--min-score", type=float, default=60.0)
    batch.set_defaults(func=cmd_batch)

    pipeline = subparsers.add_parser("pipeline", help="applications and signal")
    add_common(pipeline)
    pipeline.add_argument("--limit", type=int, default=40)
    pipeline.add_argument("--keywords", action="store_true",
                          help="most-requested keywords across every JD seen")
    pipeline.add_argument("--set-outcome", nargs=2,
                          metavar=("APPLICATION_ID", "OUTCOME"))
    pipeline.set_defaults(func=cmd_pipeline)

    serve = subparsers.add_parser("serve", help="run the local web UI")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8765)
    serve.set_defaults(func=cmd_serve)

    ica = subparsers.add_parser("ica-probe",
                                help="discover the ICA gateway wire format")
    ica.set_defaults(func=cmd_ica_probe)

    ica_models = subparsers.add_parser(
        "ica-models",
        help="list models on the ICA gateway and validate ICA_MODEL")
    ica_models.add_argument("--namespace", choices=config.ICA_NAMESPACES,
                            help=f"default: {config.ICA_NAMESPACE}")
    ica_models.add_argument("--grep", help="filter the listing")
    ica_models.set_defaults(func=cmd_ica_models)

    boards = subparsers.add_parser("boards", help="probe ATS board tokens")
    boards.add_argument("--check", action="store_true", default=True)
    boards.add_argument("--kind", choices=("greenhouse", "lever", "ashby"),
                        default="greenhouse")
    boards.add_argument("--token")
    boards.set_defaults(func=cmd_boards)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("\n  interrupted\n")
        return 130
    except (llm.LLMError, FileNotFoundError, ValueError) as exc:
        print(f"\n  ERROR: {exc}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
