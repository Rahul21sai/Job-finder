"""Oracle Recruiting Cloud (Fusion HCM) candidate-experience REST adapter.

Reaches JPMorgan Chase (1,666 open requisitions) and American Express, neither
of which publishes a Greenhouse/Lever/Ashby board.

Two unobvious things:

1. **The `finder` parameter is a string with its own internal grammar** — a
   semicolon after the finder name, commas between its arguments — and it is
   order-sensitive. It is built literally here rather than through
   `urlencode`, which would percent-encode the delimiters into a 400. Only the
   keyword *value* is quoted, so a multi-word keyword cannot break the URL
   while the delimiters stay literal.
2. **The host is usually not the vanity domain.**
   `careers.americanexpress.com` 302s to `egug.fa.us2.oraclecloud.com`, so the
   host is recorded per company rather than derived from the company name.

Only the first page is requested, and `sortBy=POSTING_DATES_DESC` makes that the
newest requisitions. For a monitor that runs daily that is the whole point of
interest; paging 1,666 requisitions to re-read a tail that has not changed would
be a lot of traffic for no new information.
"""
from __future__ import annotations

import json
import urllib.parse

from .base import JobPosting, fetch, html_to_text

REQS_PATH = "/hcmRestApi/resources/latest/recruitingCEJobRequisitions"
JOB_URL = "https://{host}/hcmUI/CandidateExperience/en/sites/{site}/job/{req}"

#: (host, site_number, company) — verified live, see the plan's Task 1.
SEEDS = [
    ("jpmc.fa.oraclecloud.com", "CX_1001", "JPMorgan Chase"),
    ("egug.fa.us2.oraclecloud.com", "CX_1", "American Express"),
]


class BoardError(RuntimeError):
    """The endpoint answered, but not with a requisition list."""


def _finder(site_number: str, limit: int, keyword: str) -> str:
    """`findReqs;siteNumber=CX_1001,limit=20,sortBy=...[,keyword=...]`.

    Built by concatenation on purpose. The semicolon and the commas are part of
    the finder's own syntax, not URL syntax, and the argument order matters.
    """
    parts = [f"siteNumber={site_number}",
             f"limit={limit}",
             "sortBy=POSTING_DATES_DESC"]
    if keyword:
        parts.append(f"keyword={urllib.parse.quote(keyword, safe='')}")
    return "findReqs;" + ",".join(parts)


def _url(host: str, site_number: str, keyword: str, limit: int) -> str:
    return (f"https://{host}{REQS_PATH}?onlyData=true"
            f"&finder={_finder(site_number, limit, keyword)}")


def _text(value) -> str:
    return "" if value is None else str(value)


def _location(req: dict) -> str:
    """PrimaryLocation, else Location, else the secondary location names.

    India location strings are not normalisable by substring match — Stripe's
    board alone spells Bangalore seven ways — so this preserves what the ATS
    said instead of trying to canonicalise here.
    """
    primary = _text(req.get("PrimaryLocation") or req.get("Location")).strip()
    if primary:
        return primary
    names: list[str] = []
    for entry in req.get("secondaryLocations") or []:
        if isinstance(entry, dict):
            name = _text(entry.get("Name") or entry.get("name")).strip()
        else:
            name = _text(entry).strip()
        if name and name not in names:
            names.append(name)
    return "; ".join(names)


def _description(req: dict) -> str:
    raw = _text(req.get("ShortDescription") or req.get("Description"))
    return html_to_text(raw) if raw.strip() else ""


def jobs(host: str, site_number: str, company: str, keyword: str = "",
         *, limit: int = 20) -> list[JobPosting]:
    """Newest requisitions from one Oracle candidate-experience site.

    A missing `items`, or `items` carrying no `requisitionList` at all, raises
    BoardError rather than returning nothing: an ATS answering 200 with nothing
    must not read as a healthy empty board, because that shrinks coverage with
    no error anywhere to notice. `requisitionList` present and empty is the
    genuine "nothing matched" and returns no postings.
    """
    url = _url(host, site_number, keyword, limit)
    # base.fetch is used rather than a private requests.get so the whole adapter
    # has one patchable seam. Its Accept header carries application/json plus
    # */*, so negotiation on this JSON-only resource cannot fail.
    try:
        payload = json.loads(fetch(url))
    except (TypeError, ValueError) as exc:
        raise BoardError(f"{url} did not return JSON") from exc

    items = payload.get("items") if isinstance(payload, dict) else None
    if not items or not isinstance(items, list):
        raise BoardError(
            f"{url} answered without an items array. That is not an empty "
            f"board, it is an endpoint that did not do what was asked."
        )
    first = items[0] if isinstance(items[0], dict) else {}
    if "requisitionList" not in first:
        raise BoardError(
            f"{url} answered with items but no requisitionList key. Same "
            f"hazard as a missing items array: silently zero requisitions."
        )

    source = f"oracle:{host.split('.')[0] or host}"
    out: list[JobPosting] = []
    for req in first.get("requisitionList") or []:
        if not isinstance(req, dict):
            continue
        req_id = _text(req.get("Id")).strip()
        out.append(JobPosting(
            source=source,
            company=company,
            title=_text(req.get("Title")).strip(),
            location=_location(req),
            url=(JOB_URL.format(host=host, site=site_number, req=req_id)
                 if req_id else ""),
            description=_description(req),
            posted_at=_text(req.get("PostedDate"))[:10],
        ))
    return out
