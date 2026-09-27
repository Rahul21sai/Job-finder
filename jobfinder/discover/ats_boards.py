"""Public ATS board endpoints: Greenhouse, Lever, Ashby.

These are documented, unauthenticated, JSON, and intended for public
consumption — no login, no scraping, no ToS problem, no ban risk.

Coverage caveat worth being clear about: this reaches startups and mid-size
product companies. It does not reach JPMorgan, Goldman Sachs, Visa or Apple,
which run Workday or Taleo and publish no public API. Those stay manual-URL.
"""
from __future__ import annotations

import json

from .. import config
from .base import JobPosting, fetch, html_to_text

GREENHOUSE_URL = "https://boards-api.greenhouse.io/v1/boards/{token}/jobs"
LEVER_URL = "https://api.lever.co/v0/postings/{token}?mode=json"
ASHBY_URL = ("https://api.ashbyhq.com/posting-api/job-board/{token}"
             "?includeCompensation=false")


class BoardError(RuntimeError):
    pass


def _json(url: str):
    try:
        return json.loads(fetch(url))
    except json.JSONDecodeError as exc:
        raise BoardError(f"{url} did not return JSON") from exc


def _clean(raw: str | None) -> str:
    if not raw:
        return ""
    # Greenhouse returns HTML-escaped HTML; Lever returns HTML.
    text = raw.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    return html_to_text(text)


def greenhouse(token: str, company: str | None = None,
               with_content: bool = False) -> list[JobPosting]:
    """Postings from a Greenhouse board.

    with_content=False by default. Adding ?content=true returns the full JD HTML
    for every posting, which across ~20 boards means 7,000 descriptions, a
    three-minute fetch and a 48MB database — to score a list where all that is
    needed is the title and location. `jf apply` re-fetches the full JD from the
    posting URL for the one job actually being applied to.
    """
    url = GREENHOUSE_URL.format(token=token)
    if with_content:
        url += "?content=true"
    payload = _json(url)
    out: list[JobPosting] = []
    for job in payload.get("jobs", []):
        location = (job.get("location") or {}).get("name", "")
        out.append(JobPosting(
            source=f"greenhouse:{token}",
            company=company or config.company_name(token),
            title=job.get("title", ""),
            location=location,
            url=job.get("absolute_url", ""),
            description=_clean(job.get("content")),
            posted_at=(job.get("updated_at") or "")[:10],
        ))
    return out


def lever(token: str, company: str | None = None) -> list[JobPosting]:
    payload = _json(LEVER_URL.format(token=token))
    out: list[JobPosting] = []
    for job in payload if isinstance(payload, list) else []:
        categories = job.get("categories") or {}
        out.append(JobPosting(
            source=f"lever:{token}",
            company=company or config.company_name(token),
            title=job.get("text", ""),
            location=categories.get("location", ""),
            url=job.get("hostedUrl", ""),
            description=_clean(job.get("descriptionPlain")
                               or job.get("description")),
        ))
    return out


def ashby(token: str, company: str | None = None) -> list[JobPosting]:
    payload = _json(ASHBY_URL.format(token=token))
    out: list[JobPosting] = []
    for job in payload.get("jobs", []):
        out.append(JobPosting(
            source=f"ashby:{token}",
            company=company or config.company_name(token),
            title=job.get("title", ""),
            location=job.get("location", ""),
            url=job.get("jobUrl", ""),
            description=_clean(job.get("descriptionPlain")
                               or job.get("descriptionHtml")),
            posted_at=(job.get("publishedAt") or "")[:10],
        ))
    return out


BOARD_KINDS = ("greenhouse", "lever", "ashby")


def adapter(kind: str):
    """Resolve a board adapter by name at call time.

    Deliberately not a dict of function objects: a dict captured at import time
    freezes the references, which makes the adapters unpatchable in tests and
    silently ignores any later override.
    """
    if kind not in BOARD_KINDS:
        return None
    return globals().get(kind)


def probe(kind: str, token: str) -> tuple[bool, str]:
    """Check whether a board token is real, without ingesting anything."""
    fn = adapter(kind)
    if fn is None:
        return False, f"unknown board type {kind!r}"
    try:
        postings = fn(token)
    except Exception as exc:  # noqa: BLE001 - reported, not raised
        return False, f"{type(exc).__name__}: {exc}"
    return True, f"{len(postings)} posting(s)"
