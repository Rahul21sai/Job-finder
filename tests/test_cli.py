"""The jf.py command surface, driven through main() with stubs.

Covers the argument wiring, exit codes and persistence that the pipeline tests
skip by calling tailor.run() directly.
"""
import json
from pathlib import Path

import pytest

import jf
from jobfinder import compiler, config, latex, llm, notify, store

from .pdfbuild import write_pdf
from .test_pipeline_stub import CANNED_KEYWORDS, JD, make_tailored


@pytest.fixture
def cli(monkeypatch, tmp_path, master_tex):
    """Isolated DB, isolated output dir, stubbed LLM and compiler."""
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-stub")

    master = tmp_path / "master.tex"
    master.write_text(master_tex, encoding="utf-8")

    jd = tmp_path / "jd.txt"
    jd.write_text(JD, encoding="utf-8")

    state = {"tailored": make_tailored(master_tex),
             "metadata": {"keywords": CANNED_KEYWORDS,
                          "subject": "SDE | Java | Python | AWS",
                          "changes_summary": "Reframed toward backend."}}

    def fake_call(system_prompt, user_prompt, **kwargs):
        llm.last_usage = llm.Usage("stub", "stub", 100, 50)
        if "ATS keyword extraction" in system_prompt:
            return json.dumps(state["metadata"])
        return state["tailored"]

    monkeypatch.setattr(llm, "call_llm", fake_call)
    monkeypatch.setattr(compiler, "find_engine",
                        lambda: compiler.Engine("stub", "stub", False))
    monkeypatch.setattr(
        compiler, "compile_tex",
        lambda tex, out, base, engine=None: write_pdf(
            Path(out) / f"{base}.pdf", latex.tex_to_text(tex)))
    monkeypatch.setattr(compiler, "master_page_count",
                        lambda m, engine=None: 1)

    return {"master": str(master), "jd": str(jd),
            "out": str(tmp_path / "out"), "state": state, "tmp": tmp_path}


def base_args(cli, *extra):
    return ["tailor", "--resume", cli["master"], "--jd", cli["jd"],
            "--output", cli["out"], "--company", "Amazon",
            "--role", "Software Development Engineer", *extra]


class TestTailorCommand:
    def test_exit_zero_and_artifacts(self, cli):
        assert jf.main(base_args(cli)) == 0
        out = Path(cli["out"])
        assert len(list(out.glob("*.pdf"))) == 1
        assert len(list(out.glob("*.tex"))) == 1
        assert len(list(out.glob("*_metadata.json"))) == 1

    def test_summary_card_is_printed(self, cli, capsys):
        jf.main(base_args(cli))
        printed = capsys.readouterr().out
        assert "RESUME PIPELINE COMPLETE" in printed
        assert "Naga Sai Rahul Vudumula - Resume (Amazon)" in printed
        assert "ATS score" in printed
        assert "[PASS] fabrication" in printed

    def test_records_the_application(self, cli):
        jf.main(base_args(cli))
        with store.session(config.DB_PATH) as conn:
            rows = store.list_applications(conn)
        assert len(rows) == 1
        assert rows[0]["company"] == "Amazon"
        assert rows[0]["outcome"] == "prepared"
        assert rows[0]["page_count"] == 1
        assert rows[0]["ats_coverage"] > 0

    def test_fabrication_returns_exit_code_two(self, cli, capsys):
        cli["state"]["tailored"] = cli["state"]["tailored"].replace(
            "Java, Python, JavaScript", "Java, Python, JavaScript, Kubernetes")
        assert jf.main(base_args(cli)) == 2
        assert "ABORTED" in capsys.readouterr().out

    def test_blocked_run_is_not_recorded(self, cli):
        cli["state"]["tailored"] = cli["state"]["tailored"].replace(
            "Java, Python, JavaScript", "Java, Python, JavaScript, Kubernetes")
        jf.main(base_args(cli))
        with store.session(config.DB_PATH) as conn:
            assert store.list_applications(conn) == []

    def test_allow_new_claims_succeeds(self, cli):
        cli["state"]["tailored"] = cli["state"]["tailored"].replace(
            "Java, Python, JavaScript", "Java, Python, JavaScript, Kubernetes")
        assert jf.main(base_args(cli, "--allow-new-claims")) == 0

    def test_skip_compile_produces_no_pdf(self, cli):
        assert jf.main(base_args(cli, "--skip-compile")) == 0
        assert list(Path(cli["out"]).glob("*.pdf")) == []
        assert list(Path(cli["out"]).glob("*.tex"))

    def test_missing_jd_file_exits_one(self, cli, capsys):
        code = jf.main(["tailor", "--resume", cli["master"],
                        "--jd", str(cli["tmp"] / "nope.txt"),
                        "--company", "X", "--role", "Y"])
        assert code == 1
        assert "ERROR" in capsys.readouterr().out

    def test_compile_error_returns_exit_code_three(self, cli, monkeypatch,
                                                   capsys):
        def boom(tex, out, base, engine=None):
            raise compiler.CompileError(
                "no PDF", log_tail="! Undefined control sequence.")
        monkeypatch.setattr(compiler, "compile_tex", boom)
        assert jf.main(base_args(cli)) == 3
        printed = capsys.readouterr().out
        assert "COMPILE FAILED" in printed
        assert "Undefined control sequence" in printed


class TestPipelineCommand:
    def test_empty_pipeline_is_not_an_error(self, cli, capsys):
        assert jf.main(["pipeline"]) == 0
        assert "no applications" in capsys.readouterr().out

    def test_lists_after_a_tailor(self, cli, capsys):
        jf.main(base_args(cli))
        assert jf.main(["pipeline"]) == 0
        printed = capsys.readouterr().out
        assert "Applications" in printed
        assert "Amazon" in printed

    def test_set_outcome(self, cli):
        jf.main(base_args(cli))
        with store.session(config.DB_PATH) as conn:
            app_id = store.list_applications(conn)[0]["id"]
        assert jf.main(["pipeline", "--set-outcome", str(app_id),
                        "interview"]) == 0
        with store.session(config.DB_PATH) as conn:
            assert store.list_applications(conn)[0]["outcome"] == "interview"

    def test_keyword_report(self, cli, capsys):
        jf.main(base_args(cli))
        capsys.readouterr()
        assert jf.main(["pipeline", "--keywords", "--resume",
                        cli["master"]]) == 0
        printed = capsys.readouterr().out
        assert "target market" in printed
        assert "java" in printed.lower()
        assert "ON CV" in printed


class TestApplyCommand:
    def _store_job(self, description=JD):
        from jobfinder.discover.base import JobPosting
        with store.session(config.DB_PATH) as conn:
            job_id, _ = store.upsert_job(conn, JobPosting(
                source="test", company="Amazon",
                title="Software Development Engineer",
                location="Bengaluru", url="https://example.com/j",
                description=description))
        return job_id

    def test_applies_a_stored_job(self, cli, capsys):
        job_id = self._store_job()
        code = jf.main(["apply", str(job_id), "--resume", cli["master"],
                        "--output", cli["out"]])
        assert code == 0
        printed = capsys.readouterr().out
        assert "RESUME PIPELINE COMPLETE" in printed
        assert "https://example.com/j" in printed

    def test_links_the_application_to_the_job(self, cli):
        job_id = self._store_job()
        jf.main(["apply", str(job_id), "--resume", cli["master"],
                 "--output", cli["out"]])
        with store.session(config.DB_PATH) as conn:
            assert store.list_applications(conn)[0]["job_id"] == job_id

    def test_mark_applied_sets_both_states(self, cli):
        job_id = self._store_job()
        jf.main(["apply", str(job_id), "--resume", cli["master"],
                 "--output", cli["out"], "--mark-applied"])
        with store.session(config.DB_PATH) as conn:
            assert store.list_applications(conn)[0]["outcome"] == "applied"
            assert store.get_job(conn, job_id)["status"] == "applied"

    def test_unknown_job_id_exits_one(self, cli, capsys):
        assert jf.main(["apply", "999", "--resume", cli["master"]]) == 1
        assert "No job with id 999" in capsys.readouterr().out

    def test_thin_description_gives_actionable_guidance(self, cli, capsys,
                                                        monkeypatch):
        monkeypatch.setattr("jobfinder.discover.manual.jd_from_url",
                            lambda url: (_ for _ in ()).throw(
                                ValueError("client-side render")))
        job_id = self._store_job(description="too short")
        assert jf.main(["apply", str(job_id), "--resume", cli["master"]]) == 1
        printed = capsys.readouterr().out
        assert "Not enough job description" in printed
        assert "jf.py tailor" in printed

    def test_role_override(self, cli):
        job_id = self._store_job()
        jf.main(["apply", str(job_id), "--resume", cli["master"],
                 "--output", cli["out"], "--role", "Backend Engineer"])
        with store.session(config.DB_PATH) as conn:
            assert store.list_applications(conn)[0]["role"] == \
                   "Backend Engineer"


class TestBatchCommand:
    def test_from_a_jobs_file(self, cli, capsys):
        jobs = cli["tmp"] / "jobs.json"
        jobs.write_text(json.dumps([
            {"company": "Amazon", "role": "SDE", "jd": cli["jd"]},
            {"company": "Target", "role": "Engineer", "jd": cli["jd"]},
        ]), encoding="utf-8")
        assert jf.main(["batch", "--jobs", str(jobs), "--resume",
                        cli["master"], "--output", cli["out"]]) == 0
        printed = capsys.readouterr().out
        assert "BATCH SUMMARY" in printed
        assert "Amazon" in printed and "Target" in printed
        with store.session(config.DB_PATH) as conn:
            assert len(store.list_applications(conn)) == 2

    def test_one_failure_does_not_stop_the_run(self, cli, capsys):
        jobs = cli["tmp"] / "jobs.json"
        jobs.write_text(json.dumps([
            {"company": "Broken", "role": "X", "jd": "/nonexistent/path.txt"},
            {"company": "Amazon", "role": "SDE", "jd": cli["jd"]},
        ]), encoding="utf-8")
        assert jf.main(["batch", "--jobs", str(jobs), "--resume",
                        cli["master"], "--output", cli["out"]]) == 0
        assert "FAILED" in capsys.readouterr().out
        with store.session(config.DB_PATH) as conn:
            assert len(store.list_applications(conn)) == 1

    def test_inline_jd_text_in_the_jobs_file(self, cli):
        jobs = cli["tmp"] / "jobs.json"
        jobs.write_text(json.dumps([
            {"company": "Acme", "role": "Engineer", "jd_text": JD}]),
            encoding="utf-8")
        assert jf.main(["batch", "--jobs", str(jobs), "--resume",
                        cli["master"], "--output", cli["out"]]) == 0

    def test_requires_jobs_or_top(self, cli, capsys):
        assert jf.main(["batch", "--resume", cli["master"]]) == 1
        assert "--jobs" in capsys.readouterr().out


def _fixture_jobs():
    from jobfinder.discover.base import JobPosting
    return [
        JobPosting(source="greenhouse:acme", company="Acme",
                   title="Software Engineer, Backend",
                   location="Bengaluru, India", url="https://x/1",
                   description="Java, AWS, REST APIs. New grads welcome."),
        JobPosting(source="greenhouse:acme", company="Acme",
                   title="Staff Engineer", location="Remote",
                   url="https://x/2", description="10+ years required."),
    ]


class TestFindAndBoards:
    def test_find_with_no_sources_configured(self, cli, monkeypatch, capsys):
        from jobfinder.discover import board_registry
        monkeypatch.setattr(config, "GREENHOUSE_BOARDS", [])
        monkeypatch.setattr(config, "LEVER_BOARDS", [])
        monkeypatch.setattr(config, "ASHBY_BOARDS", [])
        monkeypatch.setattr(config, "RSS_FEEDS", [])
        # Board tokens now come from two places: config.py's curated lists and
        # data/targets/ats_map.json, the 93 boards resolved from the source PDFs.
        # Emptying only the config lists no longer means "nothing configured",
        # so the registry has to be silenced too or this asserts the wrong
        # thing.
        monkeypatch.setattr(board_registry, "load",
                            lambda *a, **k: {"greenhouse": [], "lever": [],
                                             "ashby": []})
        monkeypatch.delenv("ADZUNA_APP_ID", raising=False)
        assert jf.main(["find", "--resume", cli["master"]]) == 0
        printed = capsys.readouterr().out
        assert "no boards configured" in printed
        assert "adzuna skipped" in printed

    def test_find_scores_and_stores(self, cli, monkeypatch, capsys):
        from jobfinder.discover import ats_boards
        monkeypatch.setattr(config, "GREENHOUSE_BOARDS", ["acme"])
        monkeypatch.setattr(ats_boards, "greenhouse",
                            lambda token, company=None: _fixture_jobs())
        assert jf.main(["find", "--resume", cli["master"],
                        "--min-score", "0"]) == 0
        assert "FIT" in capsys.readouterr().out
        with store.session(config.DB_PATH) as conn:
            assert len(store.list_jobs(conn)) == 2

    def test_find_is_idempotent(self, cli, monkeypatch):
        from jobfinder.discover import ats_boards
        monkeypatch.setattr(config, "GREENHOUSE_BOARDS", ["acme"])
        monkeypatch.setattr(ats_boards, "greenhouse",
                            lambda token, company=None: _fixture_jobs())
        jf.main(["find", "--resume", cli["master"], "--min-score", "0"])
        jf.main(["find", "--resume", cli["master"], "--min-score", "0"])
        with store.session(config.DB_PATH) as conn:
            assert len(store.list_jobs(conn)) == 2, "second run duplicated rows"

    def test_boards_with_nothing_configured_exits_one(self, monkeypatch,
                                                      capsys):
        monkeypatch.setattr(config, "GREENHOUSE_BOARDS", [])
        monkeypatch.setattr(config, "LEVER_BOARDS", [])
        monkeypatch.setattr(config, "ASHBY_BOARDS", [])
        assert jf.main(["boards"]) == 1
        assert "No boards configured" in capsys.readouterr().out

    def test_boards_probe_reports_a_dead_token(self, monkeypatch, capsys):
        from jobfinder.discover import ats_boards
        monkeypatch.setattr(ats_boards, "fetch",
                            lambda url, timeout=None: "<html>404</html>")
        assert jf.main(["boards", "--kind", "greenhouse",
                        "--token", "nope"]) == 0
        assert "FAIL" in capsys.readouterr().out


class TestDailyCommand:
    """`jf daily` — the unattended morning run.

    The sweep is stubbed at run_sources, which is the whole fetch layer: that
    keeps scoring, dedup, upsert, the gate and the persistence path real while
    the autouse socket fixture stays satisfied.
    """

    @staticmethod
    def _sources(monkeypatch, postings=None, notes=None):
        found = list(postings if postings is not None else _fixture_jobs())
        monkeypatch.setattr(
            jf, "run_sources",
            lambda profile, cfg, verbose=True: (found, list(notes or [])))

    @staticmethod
    def _telegram(monkeypatch, ok=True):
        """A configured bot whose send() reports `ok`. notify.send never raises
        by contract, so a failure is a False return, not an exception."""
        monkeypatch.setattr(notify, "configured", lambda cfg: True)
        monkeypatch.setattr(notify, "send", lambda text, cfg: ok)

    @staticmethod
    def _state(cli):
        return cli["tmp"] / "daily_state.json"

    def test_no_sources_configured_exits_zero_and_says_so(self, cli, monkeypatch,
                                                          capsys):
        """Nothing configured is a quiet morning, not a failure. 0 eligible is
        the normal case here — Visa India had 1 of 45 — so it has to read as a
        calm report or it trains him to ignore the message."""
        self._sources(monkeypatch, postings=[],
                      notes=["greenhouse: no boards configured"])
        assert jf.main(["daily", "--resume", cli["master"]]) == 0
        printed = capsys.readouterr().out
        assert "no boards configured" in printed
        assert "0 eligible, 0 to eyeball" in printed
        assert "the board was quiet" in printed
        assert "FAIL" not in printed and "Traceback" not in printed

    def test_scan_gate_and_persist_all_happen(self, cli, monkeypatch, capsys):
        self._sources(monkeypatch)
        assert jf.main(["daily", "--resume", cli["master"]]) == 0
        with store.session(config.DB_PATH) as conn:
            assert len(store.list_jobs(conn)) == 2
            assert len(store.list_by_eligibility(conn, "eligible")) == 1
            assert len(store.list_by_eligibility(conn, "rejected")) == 1
        printed = capsys.readouterr().out
        assert "Acme - Software Engineer, Backend" in printed
        assert "Staff Engineer" not in printed
        assert "(not sent — add --send)" in printed

    def test_without_send_the_watermark_is_untouched(self, cli, monkeypatch):
        """A dry run at 10pm must not eat tomorrow's alert."""
        self._sources(monkeypatch)
        assert jf.main(["daily", "--resume", cli["master"]]) == 0
        assert not self._state(cli).exists()

    def test_since_suppresses_a_repeat(self, cli, monkeypatch, capsys):
        """The point of the whole exercise: a digest that re-lists the same rows
        every morning gets ignored, and then it fails on the day that matters."""
        self._sources(monkeypatch)
        self._telegram(monkeypatch, ok=True)

        assert jf.main(["daily", "--resume", cli["master"], "--send"]) == 0
        first = capsys.readouterr().out
        assert "Software Engineer, Backend" in first
        assert "1 eligible" in first
        assert self._state(cli).exists()

        assert jf.main(["daily", "--resume", cli["master"], "--send"]) == 0
        second = capsys.readouterr().out
        assert "0 eligible, 0 to eyeball" in second
        assert "Software Engineer, Backend" not in second
        # Still eligible in the database — suppressed from the brief, not
        # dropped from the tool.
        with store.session(config.DB_PATH) as conn:
            assert len(store.list_by_eligibility(conn, "eligible")) == 1

    def test_send_failure_exits_one_without_losing_the_scan(self, cli,
                                                            monkeypatch,
                                                            capsys):
        self._sources(monkeypatch)
        self._telegram(monkeypatch, ok=False)

        assert jf.main(["daily", "--resume", cli["master"], "--send"]) == 1
        printed = capsys.readouterr().out
        assert "SEND FAILED" in printed
        assert "scan ok" in printed
        # The scan's verdicts are persisted before anything is sent.
        with store.session(config.DB_PATH) as conn:
            assert len(store.list_by_eligibility(conn, "eligible")) == 1
        # And the watermark did not move, so the undelivered req is still news.
        assert not self._state(cli).exists()

    def test_an_undelivered_requisition_is_retried_next_run(self, cli,
                                                            monkeypatch,
                                                            capsys):
        self._sources(monkeypatch)
        self._telegram(monkeypatch, ok=False)
        assert jf.main(["daily", "--resume", cli["master"], "--send"]) == 1
        capsys.readouterr()

        self._telegram(monkeypatch, ok=True)
        assert jf.main(["daily", "--resume", cli["master"], "--send"]) == 0
        printed = capsys.readouterr().out
        assert "Software Engineer, Backend" in printed, \
            "a req that never reached the phone must appear in the next brief"

    def test_missing_telegram_config_exits_one(self, cli, monkeypatch, capsys):
        self._sources(monkeypatch)
        monkeypatch.setattr(config, "TELEGRAM_BOT_TOKEN", "")
        monkeypatch.setattr(config, "TELEGRAM_CHAT_ID", "")
        assert jf.main(["daily", "--resume", cli["master"], "--send"]) == 1
        printed = capsys.readouterr().out
        assert "TELEGRAM_BOT_TOKEN" in printed
        assert "BotFather" in printed

    def test_a_dead_sweep_is_a_line_not_a_traceback(self, cli, monkeypatch,
                                                    capsys):
        """Task Scheduler's history is not a place to read a stack trace, and
        yesterday's verdicts are still worth briefing on."""
        def boom(profile, cfg, verbose=True):
            raise RuntimeError("every source timed out")
        monkeypatch.setattr(jf, "run_sources", boom)

        code = jf.main(["daily", "--resume", cli["master"]])
        printed = capsys.readouterr().out
        assert code == 1
        assert "SCAN FAILED" in printed
        assert "every source timed out" in printed
        assert "Traceback" not in printed
        assert "Req Radar" in printed, "the brief must still be produced"

    def test_a_corrupt_watermark_reads_as_never_delivered(self, cli,
                                                          monkeypatch, capsys):
        """Erring this way costs one over-full digest. Erring the other way
        costs a requisition."""
        self._state(cli).write_text("{not json", encoding="utf-8")
        self._sources(monkeypatch)
        assert jf.main(["daily", "--resume", cli["master"]]) == 0
        assert "1 eligible" in capsys.readouterr().out

    def test_appends_a_timestamped_line_to_the_log(self, cli, monkeypatch):
        self._sources(monkeypatch)
        jf.main(["daily", "--resume", cli["master"]])
        jf.main(["daily", "--resume", cli["master"]])
        lines = (cli["tmp"] / "daily.log").read_text(
            encoding="utf-8").strip().splitlines()
        assert len(lines) == 2
        assert lines[0].startswith("20")            # ISO-8601 stamp
        assert "scan=ok" in lines[0]
        assert "send=skipped" in lines[0]
        assert "exit=0" in lines[0]

    def test_no_classify_skips_the_classifier(self, cli, monkeypatch, capsys):
        def refuse(*args, **kwargs):
            raise AssertionError("the classifier must not run")
        self._sources(monkeypatch)
        monkeypatch.setattr(llm, "call_llm", refuse)
        assert jf.main(["daily", "--resume", cli["master"],
                        "--no-classify"]) == 0


class TestDoctorCommand:
    def test_reports_and_returns_nonzero_when_blocked(self, cli, monkeypatch,
                                                      capsys):
        monkeypatch.setattr(compiler, "find_engine", lambda: None)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        monkeypatch.delenv("ICA_API_KEY", raising=False)
        monkeypatch.setattr(config, "DEFAULT_PROVIDER", "anthropic")
        code = jf.main(["doctor", "--resume", cli["master"]])
        printed = capsys.readouterr().out
        assert "ENVIRONMENT CHECK" in printed
        assert "need attention" in printed
        assert code == 1

    def test_lists_the_master_sections(self, cli, capsys):
        jf.main(["doctor", "--resume", cli["master"]])
        printed = capsys.readouterr().out
        assert "Technical Skills" in printed
        assert "Experience" in printed

    def test_ping_catches_a_rejected_credential(self, cli, monkeypatch, capsys):
        """check_key() only proves a key is present. ICA developer keys expire,
        so a setup that worked last month fails with the wiring intact."""
        monkeypatch.setattr(config, "DEFAULT_PROVIDER", "anthropic")

        def reject(*args, **kwargs):
            raise llm.LLMError('HTTP 401\n{"error":"Developer API key has '
                               'expired"}\nregenerate the key')

        monkeypatch.setattr(llm, "call_llm", reject)
        code = jf.main(["doctor", "--resume", cli["master"], "--ping"])
        printed = capsys.readouterr().out
        assert "expired" in printed
        assert "regenerate" in printed
        assert code == 1

    def test_ping_passes_on_a_working_credential(self, cli, monkeypatch,
                                                capsys):
        monkeypatch.setattr(config, "DEFAULT_PROVIDER", "anthropic")
        monkeypatch.setattr(llm, "call_llm", lambda *a, **k: "OK")
        jf.main(["doctor", "--resume", cli["master"], "--ping"])
        assert "credential works" in capsys.readouterr().out
