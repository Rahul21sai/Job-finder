import json
import pytest
from jobfinder.discover import internal_boards as ib

AMAZON = {"hits": 1, "jobs": [{
    "title": "Software Development Engineer", "location": "IN, KA, Bengaluru",
    "job_path": "/en/jobs/3001/sde", "posted_date": "September 18, 2026",
    "basic_qualifications": "1+ years of non-internship professional software "
                            "development experience",
    "preferred_qualifications": "", "description": "Build things."}]}

APPLE = {"totalRecords": 1, "searchResults": [{
    "postingTitle": "Software Engineer", "positionId": "200612345",
    "locations": [{"name": "Bengaluru"}], "postingDate": "September 20, 2026",
    "jobSummary": "Work on iOS."}]}

ATLASSIAN = [
    {"title": "Backend Software Engineer II", "locations": "Bengaluru, India",
     "apply_url": "https://atlassian.com/apply/1", "id": "1"},
    {"title": "Backend Software Engineer II", "locations": "Sydney, Australia",
     "apply_url": "https://atlassian.com/apply/2", "id": "2"},
]

AMD = {"totalCount": 1, "jobs": [{"data": {
    "title": "Software Development Engineer", "city": "Bangalore",
    "state": "Karnataka", "country": "India", "req_id": "AMD1",
    "apply_url": "https://careers.amd.com/job/AMD1",
    "description": "Firmware work."}}]}


def test_amazon_keeps_qualifications_in_description(monkeypatch):
    monkeypatch.setattr(ib, "fetch", lambda url, **kw: json.dumps(AMAZON))
    out = ib.amazon("software development engineer")
    assert len(out) == 1
    # The eligibility gate reads the qualifications block, so it must survive.
    assert "1+ years" in out[0].description
    assert out[0].url == "https://www.amazon.jobs/en/jobs/3001/sde"
    assert out[0].source == "amazon"


def test_apple_request_body_always_carries_format_key(monkeypatch):
    captured = {}
    def fake_post(url, body, headers=None):
        captured.update(json.loads(body))
        return json.dumps(APPLE)
    monkeypatch.setattr(ib, "_post", fake_post)
    ib.apple("software engineer")
    # Omitting `format` makes Apple return 0 results with HTTP 200 - a silent
    # empty success that looks like "no jobs in India".
    assert "format" in captured and captured["format"]


def test_apple_missing_search_results_raises(monkeypatch):
    # Review Focus #4 for Apple, which the parametrized case below cannot cover
    # because Apple goes through `_post`, not `fetch`. Step 3 requires *every*
    # fetcher to raise when its expected top-level key is absent, and Apple is
    # the one board where a 200 with no results is a known silent failure.
    monkeypatch.setattr(ib, "_post", lambda url, body, headers=None: "{}")
    with pytest.raises(ib.BoardError):
        ib.apple("software engineer")


def test_atlassian_filters_to_india(monkeypatch):
    monkeypatch.setattr(ib, "fetch", lambda url, **kw: json.dumps(ATLASSIAN))
    out = ib.atlassian()
    assert [j.location for j in out] == ["Bengaluru, India"]


def test_amd_unwraps_nested_data_key(monkeypatch):
    monkeypatch.setattr(ib, "fetch", lambda url, **kw: json.dumps(AMD))
    monkeypatch.setattr(ib.time, "sleep", lambda s: None)
    out = ib.amd("software engineer")
    assert out[0].title == "Software Development Engineer"
    assert "Bangalore" in out[0].location


@pytest.mark.parametrize("fn,payload", [
    (ib.amazon, {}), (ib.atlassian, {}), (ib.amd, {}),
])
def test_missing_expected_key_raises_rather_than_returning_empty(
        fn, payload, monkeypatch):
    # Review Focus #4.
    monkeypatch.setattr(ib, "fetch", lambda url, **kw: json.dumps(payload))
    monkeypatch.setattr(ib.time, "sleep", lambda s: None)
    with pytest.raises(ib.BoardError):
        fn() if fn is ib.atlassian else fn("engineer")
