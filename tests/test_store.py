import json

import pytest

from jobfinder import store
from jobfinder.discover.base import JobPosting


@pytest.fixture
def conn(tmp_path):
    connection = store.connect(tmp_path / "test.db")
    yield connection
    connection.close()


def posting(**overrides) -> JobPosting:
    fields = dict(source="adzuna", company="Amazon",
                  title="Software Development Engineer",
                  location="Bengaluru, India",
                  url="https://example.com/1", description="Java, AWS, REST")
    fields.update(overrides)
    return JobPosting(**fields)


class TestUpsertJob:
    def test_insert_then_recognise(self, conn):
        job_id, is_new = store.upsert_job(conn, posting())
        assert is_new
        again_id, is_new_again = store.upsert_job(conn, posting())
        assert not is_new_again
        assert again_id == job_id

    def test_same_posting_from_a_different_source_collapses(self, conn):
        """The point of fingerprinting on company+title+location rather than
        URL: an aggregator hit and the company's own board are one job."""
        store.upsert_job(conn, posting(source="adzuna", url="https://adzuna/x"))
        _, is_new = store.upsert_job(conn, posting(
            source="greenhouse:amazon", url="https://amazon.jobs/y"))
        assert not is_new
        assert conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 1

    def test_company_suffix_noise_does_not_split_a_job(self, conn):
        store.upsert_job(conn, posting(company="Acme Technologies Pvt Ltd"))
        _, is_new = store.upsert_job(conn, posting(company="Acme"))
        assert not is_new

    def test_initialised_company_names_match(self, conn):
        """J.P. Morgan and JP Morgan are one employer, not two."""
        store.upsert_job(conn, posting(company="J.P. Morgan Chase & Co."))
        _, is_new = store.upsert_job(conn, posting(company="JP Morgan Chase"))
        assert not is_new

    def test_different_title_is_a_different_job(self, conn):
        store.upsert_job(conn, posting())
        _, is_new = store.upsert_job(conn, posting(title="Backend Engineer"))
        assert is_new

    def test_refresh_fills_in_a_longer_description(self, conn):
        job_id, _ = store.upsert_job(conn, posting(description="short"))
        store.upsert_job(conn, posting(description="a much longer description"))
        assert store.get_job(conn, job_id)["description"] == \
               "a much longer description"

    def test_refresh_does_not_blank_an_existing_description(self, conn):
        job_id, _ = store.upsert_job(conn, posting(description="real text"))
        store.upsert_job(conn, posting(description=""))
        assert store.get_job(conn, job_id)["description"] == "real text"

    def test_fit_score_is_stored_and_ordered(self, conn):
        store.upsert_job(conn, posting(title="A", fit_score=40.0))
        store.upsert_job(conn, posting(title="B", fit_score=90.0))
        store.upsert_job(conn, posting(title="C", fit_score=65.0))
        assert [r["title"] for r in store.list_jobs(conn)][:3] == ["B", "C", "A"]

    def test_min_score_filter(self, conn):
        store.upsert_job(conn, posting(title="A", fit_score=40.0))
        store.upsert_job(conn, posting(title="B", fit_score=90.0))
        assert [r["title"] for r in store.list_jobs(conn, min_score=60)] == ["B"]


class TestDisplayFieldsAreRefreshed:
    """The fingerprint normalises company/title/location, so "veeva" and
    "Veeva" collapse to one row. The stored display name must track the source
    rather than staying whatever was seen first."""

    def test_company_display_name_is_updated(self, conn):
        job_id, _ = store.upsert_job(conn, posting(company="veeva"))
        store.upsert_job(conn, posting(company="Veeva"))
        assert store.get_job(conn, job_id)["company"] == "Veeva"
        assert conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 1

    def test_fit_reasons_are_refreshed(self, conn):
        job_id, _ = store.upsert_job(conn, posting(fit_score=50.0,
                                                  fit_reasons=["old rule"]))
        store.upsert_job(conn, posting(fit_score=80.0,
                                       fit_reasons=["new rule"]))
        row = store.get_job(conn, job_id)
        assert json.loads(row["fit_reasons"]) == ["new rule"]
        assert row["fit_score"] == 80.0


class TestApplications:
    def test_record_and_list(self, conn):
        job_id, _ = store.upsert_job(conn, posting())
        app_id = store.record_application(
            conn, job_id=job_id, company="Amazon", role="SDE",
            keywords=["Java", "AWS"], ats_coverage=85.0, page_count=1)
        rows = store.list_applications(conn)
        assert len(rows) == 1
        assert rows[0]["id"] == app_id
        assert rows[0]["outcome"] == "prepared"
        assert rows[0]["ats_coverage"] == 85.0

    def test_keywords_round_trip_as_json(self, conn):
        store.record_application(conn, company="X", role="Y",
                                 keywords=["a", "b"])
        assert json.loads(store.list_applications(conn)[0]["keywords"]) == \
               ["a", "b"]

    def test_guard_report_round_trips(self, conn):
        report = [{"name": "fabrication", "passed": True, "problems": []}]
        store.record_application(conn, company="X", role="Y",
                                 guard_report=report)
        stored = store.list_applications(conn)[0]["guard_report"]
        assert json.loads(stored)[0]["name"] == "fabrication"

    def test_set_outcome(self, conn):
        app_id = store.record_application(conn, company="X", role="Y")
        store.set_outcome(conn, app_id, "interview")
        assert store.list_applications(conn)[0]["outcome"] == "interview"

    def test_invalid_outcome_is_rejected(self, conn):
        app_id = store.record_application(conn, company="X", role="Y")
        with pytest.raises(ValueError):
            store.set_outcome(conn, app_id, "maybe")


class TestMarketSignal:
    """The payoff for keeping discovery and tailoring in one store."""

    def test_keyword_frequency_ranks_across_applications(self, conn):
        store.record_application(conn, company="A", role="r",
                                 keywords=["Java", "AWS", "Docker"])
        store.record_application(conn, company="B", role="r",
                                 keywords=["Java", "AWS"])
        store.record_application(conn, company="C", role="r", keywords=["Java"])
        frequency = dict(store.keyword_frequency(conn))
        assert frequency["java"] == 3
        assert frequency["aws"] == 2
        assert frequency["docker"] == 1
        assert store.keyword_frequency(conn)[0][0] == "java"

    def test_keyword_frequency_is_case_insensitive(self, conn):
        store.record_application(conn, company="A", role="r", keywords=["Java"])
        store.record_application(conn, company="B", role="r", keywords=["java"])
        assert dict(store.keyword_frequency(conn))["java"] == 2

    def test_malformed_keywords_do_not_break_the_report(self, conn):
        store.record_application(conn, company="A", role="r", keywords=["Java"])
        conn.execute("INSERT INTO applications (company, role, keywords, "
                     "created_at, updated_at, outcome) "
                     "VALUES ('B','r','not json','x','x','prepared')")
        assert dict(store.keyword_frequency(conn))["java"] == 1

    def test_coverage_by_outcome(self, conn):
        store.record_application(conn, company="A", role="r",
                                 ats_coverage=90.0, outcome="interview")
        store.record_application(conn, company="B", role="r",
                                 ats_coverage=80.0, outcome="interview")
        store.record_application(conn, company="C", role="r",
                                 ats_coverage=40.0, outcome="rejected")
        rows = {r["outcome"]: r for r in store.coverage_by_outcome(conn)}
        assert rows["interview"]["n"] == 2
        assert rows["interview"]["avg_cov"] == 85.0
        assert rows["rejected"]["avg_cov"] == 40.0


class TestSchema:
    def test_connect_is_idempotent(self, tmp_path):
        path = tmp_path / "x.db"
        store.connect(path).close()
        connection = store.connect(path)
        connection.execute("SELECT COUNT(*) FROM jobs")
        connection.close()

    def test_session_commits(self, tmp_path):
        path = tmp_path / "x.db"
        with store.session(path) as conn:
            store.upsert_job(conn, posting())
        with store.session(path) as conn:
            assert conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 1
