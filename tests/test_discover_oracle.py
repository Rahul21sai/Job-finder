import json
import pytest
from jobfinder.discover import oracle_hcm

PAYLOAD = {"items": [{"TotalJobsCount": 1666, "requisitionList": [
    {"Title": "Software Engineer II", "PostedDate": "2026-09-20",
     "Id": "210123", "PrimaryLocation": "Bengaluru, KA, India"}]}]}


def test_jobs_maps_requisition_list(monkeypatch):
    monkeypatch.setattr(oracle_hcm, "fetch", lambda url, **kw: json.dumps(PAYLOAD))
    out = oracle_hcm.jobs("jpmc.fa.oraclecloud.com", "CX_1001", "JPMorgan Chase")
    assert len(out) == 1
    assert out[0].title == "Software Engineer II"
    assert "Bengaluru" in out[0].location
    assert out[0].source == "oracle:jpmc"
    assert "210123" in out[0].url


def test_missing_items_raises_rather_than_returning_empty(monkeypatch):
    monkeypatch.setattr(oracle_hcm, "fetch", lambda url, **kw: json.dumps({}))
    with pytest.raises(oracle_hcm.BoardError):
        oracle_hcm.jobs("jpmc.fa.oraclecloud.com", "CX_1001", "JPMorgan Chase")


# ---------------------------------------------------------------------------
# Additional coverage for behaviours Task 1 Step 4 specifies but the plan's own
# tests do not exercise.
# ---------------------------------------------------------------------------

def test_finder_string_is_built_literally_and_in_order(monkeypatch):
    # The finder has its own grammar - semicolon after the finder name, commas
    # between its arguments - and it is order-sensitive. urlencode would
    # percent-encode the delimiters and the request would fail.
    seen = {}

    def capture(url, **kw):
        seen["url"] = url
        return json.dumps(PAYLOAD)

    monkeypatch.setattr(oracle_hcm, "fetch", capture)
    oracle_hcm.jobs("jpmc.fa.oraclecloud.com", "CX_1001", "JPMorgan Chase",
                    "software engineer")
    assert ("finder=findReqs;siteNumber=CX_1001,limit=20,"
            "sortBy=POSTING_DATES_DESC,keyword=software%20engineer"
            in seen["url"])
    assert seen["url"].startswith(
        "https://jpmc.fa.oraclecloud.com/hcmRestApi/resources/latest"
        "/recruitingCEJobRequisitions?onlyData=true&")


def test_keyword_element_is_omitted_when_there_is_no_keyword(monkeypatch):
    seen = {}

    def capture(url, **kw):
        seen["url"] = url
        return json.dumps(PAYLOAD)

    monkeypatch.setattr(oracle_hcm, "fetch", capture)
    oracle_hcm.jobs("jpmc.fa.oraclecloud.com", "CX_1001", "JPMorgan Chase")
    assert "keyword=" not in seen["url"]


def test_job_url_is_the_candidate_experience_path(monkeypatch):
    monkeypatch.setattr(oracle_hcm, "fetch", lambda url, **kw: json.dumps(PAYLOAD))
    out = oracle_hcm.jobs("jpmc.fa.oraclecloud.com", "CX_1001", "JPMorgan Chase")
    assert out[0].url == ("https://jpmc.fa.oraclecloud.com/hcmUI"
                          "/CandidateExperience/en/sites/CX_1001/job/210123")
    assert out[0].posted_at == "2026-09-20"


def test_location_falls_back_to_secondary_locations(monkeypatch):
    payload = {"items": [{"requisitionList": [
        {"Title": "SDE", "Id": "1",
         "secondaryLocations": [{"Name": "Bengaluru, India"},
                                {"Name": "Hyderabad, India"}]}]}]}
    monkeypatch.setattr(oracle_hcm, "fetch", lambda url, **kw: json.dumps(payload))
    out = oracle_hcm.jobs("jpmc.fa.oraclecloud.com", "CX_1001", "JPMorgan Chase")
    assert "Bengaluru, India" in out[0].location
    assert "Hyderabad, India" in out[0].location


def test_missing_requisition_list_raises_rather_than_returning_empty(monkeypatch):
    # Review Focus #4 again: `items` present but carrying no requisition list
    # at all is the same silent-shrink hazard as a missing `items`.
    monkeypatch.setattr(oracle_hcm, "fetch",
                        lambda url, **kw: json.dumps({"items": [{}]}))
    with pytest.raises(oracle_hcm.BoardError):
        oracle_hcm.jobs("jpmc.fa.oraclecloud.com", "CX_1001", "JPMorgan Chase")


def test_an_empty_requisition_list_is_a_genuine_no_match(monkeypatch):
    monkeypatch.setattr(oracle_hcm, "fetch", lambda url, **kw: json.dumps(
        {"items": [{"TotalJobsCount": 0, "requisitionList": []}]}))
    assert oracle_hcm.jobs("jpmc.fa.oraclecloud.com", "CX_1001", "JPM",
                           "nonexistent") == []


def test_seeds_carry_both_verified_hosts():
    assert oracle_hcm.SEEDS == [
        ("jpmc.fa.oraclecloud.com", "CX_1001", "JPMorgan Chase"),
        ("egug.fa.us2.oraclecloud.com", "CX_1", "American Express"),
    ]
