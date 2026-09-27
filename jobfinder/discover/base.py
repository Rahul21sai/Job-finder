"""The JobPosting record and the HTML-to-text extractor every source shares."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser

from .. import config


@dataclass
class JobPosting:
    source: str
    company: str
    title: str
    location: str = ""
    url: str = ""
    description: str = ""
    posted_at: str = ""
    fit_score: float | None = None
    fit_reasons: list[str] = field(default_factory=list)
    # The employer's own requisition id, when the source exposes one: Workday's
    # bulletFields, Oracle's Id, AMD's req_id. Referral ranking scores an exact
    # req match highest — that is the whole point of the feature — so without
    # this it can only guess from the apply URL's last path segment.
    #
    # Deliberately excluded from `fingerprint`: the same posting syndicated to
    # an aggregator and to the company's own board carries different ids (or
    # none), and including it would stop those two collapsing to one row.
    req_id: str = ""

    @property
    def fingerprint(self) -> str:
        """Stable identity for dedup across sources.

        Company plus title plus location, normalised. Deliberately excludes the
        URL: the same posting appears with different URLs on an aggregator and
        on the company's own board, and it should collapse to one row.
        """
        parts = [_normalise_key(self.company), _normalise_key(self.title),
                 _normalise_key(self.location)]
        return hashlib.sha256("|".join(parts).encode()).hexdigest()[:20]


_WS = re.compile(r"\s+")
_NOISE = re.compile(r"\b(inc|llc|llp|ltd|limited|pvt|private|corp|corporation|"
                    r"co|company|plc|gmbh|ag|sa|bv|nv|technologies|technology|"
                    r"labs|india|group|holdings|solutions|services|systems)\b")
# Runs of two or more single letters, left behind when punctuation is stripped:
# "J.P. Morgan" -> "j p morgan" -> "jp morgan", matching "JP Morgan".
_INITIALS = re.compile(r"\b(?:[a-z] )+[a-z]\b")


def _normalise_key(text: str) -> str:
    text = (text or "").lower()
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    text = _WS.sub(" ", text).strip()
    text = _INITIALS.sub(lambda m: m.group().replace(" ", ""), text)
    text = _NOISE.sub(" ", text)
    return _WS.sub(" ", text).strip()


class _TextExtractor(HTMLParser):
    SKIP = {"script", "style", "nav", "footer", "header", "noscript", "svg",
            "form", "iframe", "aside"}
    BREAK = {"p", "br", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6",
             "section", "article"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.chunks: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self._skip_depth += 1
        elif tag in self.BREAK:
            self.chunks.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip_depth:
            self._skip_depth -= 1
        elif tag in self.BREAK:
            self.chunks.append("\n")

    def handle_data(self, data):
        if not self._skip_depth and data.strip():
            self.chunks.append(data)


def html_to_text(html: str, limit: int = 12000) -> str:
    """Readable text from a job page. Capped to keep the token bill sane."""
    parser = _TextExtractor()
    try:
        parser.feed(html)
    except Exception:
        pass
    text = "".join(parser.chunks)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()[:limit]


def fetch(url: str, timeout: int | None = None) -> str:
    import requests

    response = requests.get(
        url, timeout=timeout or config.DISCOVER_TIMEOUT,
        headers={"User-Agent": config.USER_AGENT,
                 "Accept": "text/html,application/json;q=0.9,*/*;q=0.8"},
    )
    response.raise_for_status()
    return response.text


def dedupe(postings: list[JobPosting]) -> list[JobPosting]:
    """Collapse the same posting seen through multiple sources, preferring the
    variant with the longest description."""
    best: dict[str, JobPosting] = {}
    for posting in postings:
        key = posting.fingerprint
        incumbent = best.get(key)
        if incumbent is None or len(posting.description or "") > len(
                incumbent.description or ""):
            if incumbent is not None and not posting.url:
                posting.url = incumbent.url
            best[key] = posting
    return list(best.values())
