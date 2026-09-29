"""The local web UI.

The point of these tests is the contract in web.py's docstring: every route
calls the same functions the CLI does, so the UI cannot drift from the CLI. If a
route reimplements pipeline logic, that is the bug to catch.
"""
import json
import time

import pytest

from jobfinder import compiler, config, latex, llm, store
from jobfinder.discover.base import JobPosting

from .pdfbuild import write_pdf
from .test_pipeline_stub import CANNED_KEYWORDS, JD, make_tailored

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

# Stored descriptions under 400 chars trigger a re-fetch from the posting URL,
# which is real network access. Padded so the stored copy is used as-is.
STORED_JD = JD + (
    "\nAdditional details: you will own services end to end, participate in "
    "on-call rotation, review code from peers, and work with product managers "
    "to scope work. We value clear written communication and a bias toward "
    "shipping. Interview loop is a screen, a coding round and a design round.\n")


@pytest.fixture
def client(monkeypatch, tmp_path, master_tex):
    """Isolated DB and master, stubbed LLM and compiler."""
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "web.db")
    monkeypatch.setattr(config, "OUTPUT_DIR", tmp_path / "out")
    monkeypatch.setattr(config, "DEFAULT_OUTPUT", str(tmp_path / "out"))
    master = tmp_path / "master.tex"
    master.write_text(master_tex, encoding="utf-8")
    monkeypatch.setattr(config, "DEFAULT_MASTER_TEX", str(master))
    # Pin the provider as well as the key. config.DEFAULT_PROVIDER comes from
    # JF_PROVIDER, which is set in the gitignored .env - so on the dev machine it
    # is "ica" and on a clean checkout it falls back to "anthropic". Stubbing
    # only ICA_API_KEY made this suite pass here and fail for anyone who cloned
    # the repo, which is the worst shape a test failure can take. test_cli.py
    # already pins it this way.
    monkeypatch.setattr(config, "DEFAULT_PROVIDER", "ica")
    monkeypatch.setenv("ICA_API_KEY", "stub-key")

    state = {"tailored": make_tailored(master_tex)}

    def fake_call(system_prompt, user_prompt, **kwargs):
        llm.last_usage = llm.Usage("stub", "stub", 10, 5)
        if "ATS keyword extraction" in system_prompt:
            return json.dumps({"keywords": CANNED_KEYWORDS,
                               "subject": "SDE | Java | Python",
                               "changes_summary": "Reframed."})
        return state["tailored"]

    monkeypatch.setattr(llm, "call_llm", fake_call)
    monkeypatch.setattr(compiler, "find_engine",
                        lambda: compiler.Engine("stub", "stub", False))
    monkeypatch.setattr(
        compiler, "compile_tex",
        lambda tex, out, base, engine=None: write_pdf(
            f"{out}/{base}.pdf", latex.tex_to_text(tex)))
    monkeypatch.setattr(compiler, "master_page_count",
                        lambda m, engine=None: 1)

    import jobfinder.web as web_module
    web_module._TASKS.clear()
    return {"http": TestClient(web_module.app), "state": state,
            "tmp": tmp_path, "module": web_module}


def seed_job(description=STORED_JD, **kw):
    assert len(description) >= 400 or description == "short", \
        "a short description makes the route re-fetch over the network"
    fields = dict(source="ashby:openai", company="OpenAI",
                  title="Applied AI Engineer", location="Delhi, India",
                  url="https://example.com/job", description=description,
                  fit_score=80.0, fit_reasons=["title matches target"])
    fields.update(kw)
    with store.session(config.DB_PATH) as conn:
        job_id, _ = store.upsert_job(conn, JobPosting(**fields))
    return job_id


def wait_for(client, name):
    """Poll a background task until it settles."""
    for _ in range(300):
        task = client["http"].get(f"/api/task/{name}").json()
        if task.get("state") not in ("running", "idle"):
            return task
        time.sleep(0.05)
    raise AssertionError(f"{name} task never finished")


class TestPage:
    def test_index_is_self_contained_html(self, client):
        response = client["http"].get("/")
        assert response.status_code == 200
        body = response.text
        assert body.startswith("<!doctype html>")
        # No CDN dependency: the tool must work offline.
        assert "http://" not in body.replace("http://127.0.0.1", "")
        assert "<script" in body and "</html>" in body

    def test_every_tab_is_present(self, client):
        body = client["http"].get("/").text
        for tab in ("jobs", "tailor", "pipeline", "market"):
            assert f'data-tab="{tab}"' in body


class TestStatus:
    def test_reports_the_same_facts_as_doctor(self, client):
        data = client["http"].get("/api/status").json()
        assert data["engine"] == "stub"
        assert data["provider"] in config.PROVIDERS
        assert data["key_ok"] is True
        assert data["author"]
        assert data["jobs"] == 0
        assert data["applications"] == 0
        assert data["boards"] == (len(config.GREENHOUSE_BOARDS)
                                  + len(config.LEVER_BOARDS)
                                  + len(config.ASHBY_BOARDS))

    def test_missing_key_is_reported_not_fatal(self, client, monkeypatch):
        monkeypatch.delenv("ICA_API_KEY", raising=False)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        data = client["http"].get("/api/status").json()
        assert data["key_ok"] is False
        assert data["key_message"]


class TestJobs:
    def test_empty(self, client):
        assert client["http"].get("/api/jobs").json() == []

    def test_returns_scored_jobs_with_reasons(self, client):
        seed_job()
        rows = client["http"].get("/api/jobs?min_score=0").json()
        assert len(rows) == 1
        assert rows[0]["company"] == "OpenAI"
        assert rows[0]["score"] == 80.0
        assert rows[0]["reasons"] == ["title matches target"]
        assert rows[0]["has_description"] is True

    def test_min_score_filter_matches_the_cli(self, client):
        seed_job(fit_score=40.0)
        assert client["http"].get("/api/jobs?min_score=60").json() == []
        assert len(client["http"].get("/api/jobs?min_score=30").json()) == 1


class TestTailorRoute:
    def run(self, client, **form):
        response = client["http"].post("/api/tailor", data=form)
        assert response.status_code == 200, response.text
        return wait_for(client, "tailor")

    def test_pasted_jd_produces_an_application(self, client):
        task = self.run(client, company="Amazon", role="SDE", jd_text=JD)
        assert task["state"] == "done", task.get("error")
        assert task["pages"] == 1
        assert task["coverage"] is not None
        assert task["application_id"]
        with store.session(config.DB_PATH) as conn:
            rows = store.list_applications(conn)
        assert len(rows) == 1 and rows[0]["company"] == "Amazon"

    def test_guard_verdicts_are_returned_for_the_ui(self, client):
        task = self.run(client, company="Amazon", role="SDE", jd_text=JD)
        # Six guards. ats_parse was added alongside ats_text; the UI must show
        # every one, so this list is deliberately exact.
        assert [g["name"] for g in task["guards"]] == [
            "structure", "fabrication", "length", "page_count", "ats_text",
            "ats_parse"]

    def test_tailoring_a_stored_job_links_it(self, client):
        job_id = seed_job()
        task = self.run(client, job_id=job_id)
        assert task["state"] == "done", task.get("error")
        with store.session(config.DB_PATH) as conn:
            assert store.list_applications(conn)[0]["job_id"] == job_id

    def test_blocked_run_reports_the_flagged_claims(self, client):
        """"Blocked by fabrication" with no detail leaves the user nothing to
        act on, so the specific terms must reach the UI."""
        client["state"]["tailored"] = client["state"]["tailored"].replace(
            "Java, Python, JavaScript", "Java, Python, JavaScript, Kubernetes")
        task = self.run(client, company="Amazon", role="SDE", jd_text=JD)
        assert task["state"] == "blocked"
        flagged = [p for g in task["guards"] for p in g["problems"]]
        assert any("Kubernetes" in p for p in flagged)
        assert task["tex"], "the .tex path must be surfaced; nothing is lost"

    def test_allow_new_claims_lets_it_through(self, client):
        client["state"]["tailored"] = client["state"]["tailored"].replace(
            "Java, Python, JavaScript", "Java, Python, JavaScript, Kubernetes")
        task = self.run(client, company="Amazon", role="SDE", jd_text=JD,
                        allow_new_claims=True)
        assert task["state"] == "done", task.get("error")

    def test_skip_compile_produces_no_pdf(self, client):
        task = self.run(client, company="Amazon", role="SDE", jd_text=JD,
                        skip_compile=True)
        assert task["state"] == "done", task.get("error")
        assert task["pdf"] is False

    def test_thin_jd_is_rejected_with_a_reason(self, client):
        task = self.run(client, company="Amazon", role="SDE", jd_text="short")
        assert task["state"] == "error"
        assert "not enough job description" in task["error"].lower()

    def test_unknown_job_id_errors_cleanly(self, client):
        task = self.run(client, job_id=9999)
        assert task["state"] == "error"
        assert "9999" in task["error"]

    def test_concurrent_run_is_refused(self, client):
        client["module"]._set_task("tailor", state="running")
        response = client["http"].post("/api/tailor",
                                       data={"company": "A", "role": "B",
                                             "jd_text": JD})
        assert response.status_code == 409


class TestPipelineRoutes:
    def test_outcome_round_trip(self, client):
        with store.session(config.DB_PATH) as conn:
            app_id = store.record_application(conn, company="X", role="Y",
                                              keywords=["Java"],
                                              ats_coverage=70.0)
        response = client["http"].post("/api/outcome",
                                       data={"application_id": app_id,
                                             "outcome": "interview"})
        assert response.status_code == 200
        rows = client["http"].get("/api/applications").json()
        assert rows[0]["outcome"] == "interview"

    def test_invalid_outcome_is_a_400(self, client):
        with store.session(config.DB_PATH) as conn:
            app_id = store.record_application(conn, company="X", role="Y")
        response = client["http"].post("/api/outcome",
                                       data={"application_id": app_id,
                                             "outcome": "maybe"})
        assert response.status_code == 400

    def test_keyword_market_report(self, client):
        with store.session(config.DB_PATH) as conn:
            store.record_application(conn, company="A", role="r",
                                     keywords=["Java", "Kubernetes"],
                                     ats_coverage=80.0, outcome="interview")
        data = client["http"].get("/api/keywords").json()
        keywords = {k["keyword"]: k for k in data["keywords"]}
        assert keywords["java"]["count"] == 1
        # Java is on the master resume; Kubernetes is not.
        assert keywords["java"]["on_cv"] is True
        assert keywords["kubernetes"]["on_cv"] is False
        assert data["coverage_by_outcome"]

    def test_pdf_download(self, client):
        task = TestTailorRoute().run(client, company="Amazon", role="SDE",
                                     jd_text=JD)
        response = client["http"].get(f"/api/pdf/{task['application_id']}")
        assert response.status_code == 200
        assert response.content.startswith(b"%PDF")

    def test_pdf_404_for_unknown_application(self, client):
        assert client["http"].get("/api/pdf/9999").status_code == 404


class TestFindRoute:
    def test_reports_source_notes_when_nothing_configured(self, client,
                                                          monkeypatch):
        from jobfinder.discover import board_registry
        monkeypatch.setattr(config, "GREENHOUSE_BOARDS", [])
        monkeypatch.setattr(config, "LEVER_BOARDS", [])
        monkeypatch.setattr(config, "ASHBY_BOARDS", [])
        monkeypatch.setattr(config, "RSS_FEEDS", [])
        # Board tokens come from config.py AND data/targets/ats_map.json now, so
        # emptying the config lists alone leaves 93 registry boards in play.
        monkeypatch.setattr(board_registry, "load",
                            lambda *a, **k: {"greenhouse": [], "lever": [],
                                             "ashby": []})
        monkeypatch.delenv("ADZUNA_APP_ID", raising=False)
        assert client["http"].post("/api/find").status_code == 200
        task = wait_for(client, "find")
        assert task["state"] == "done", task.get("error")
        assert any("no boards configured" in n for n in task["notes"])
        assert task["found"] == 0


class TestUiCannotDriftFromCli:
    """web.py must call the same functions, not reimplement them."""

    def test_no_duplicated_pipeline_logic(self):
        source = (config.ROOT / "jobfinder" / "web.py").read_text(
            encoding="utf-8")
        # The UI orchestrates; it must not build prompts or run guards itself.
        assert "prompts." not in source
        assert "check_fabrication" not in source
        assert "inject_hypersetup" not in source
        # It must go through the shared entry points.
        assert "tailor.run(" in source
        assert "run_sources(" in source
        assert "scoring.fit_score(" in source
        assert "store.record_application(" in source
