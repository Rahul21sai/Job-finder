"""Job discovery: fan out across sources, dedupe, score.

Sources deliberately included: official APIs and public ATS boards only.

Deliberately NOT included: LinkedIn and Naukri scraping. Their terms prohibit
automated access, detection is active, and the penalty is restriction or
permanent ban of the very account being used to job-hunt. The adapter slot
below is left documented and empty so the choice stays explicit rather than
accidental.
"""
from __future__ import annotations

from . import adzuna, ats_boards, manual, rss
from .base import JobPosting, dedupe, fetch, html_to_text

__all__ = ["JobPosting", "dedupe", "fetch", "html_to_text", "manual",
           "adzuna", "ats_boards", "rss", "run_sources"]


def run_sources(profile, config_module,
                verbose: bool = True) -> tuple[list[JobPosting], list[str]]:
    """Query every configured source. Returns (postings, notes).

    A failing source never aborts the run; it appends a note. One dead board
    token should not cost the whole sweep.
    """
    postings: list[JobPosting] = []
    notes: list[str] = []

    if adzuna.configured():
        try:
            found = adzuna.search_profile(profile)
            postings += found
            notes.append(f"adzuna: {len(found)} posting(s)")
        except Exception as exc:  # noqa: BLE001 - surfaced as a note
            notes.append(f"adzuna failed: {exc}")
    else:
        notes.append("adzuna skipped: ADZUNA_APP_ID / ADZUNA_APP_KEY not set")

    # Boards and feeds are fetched concurrently: ~29 sequential HTTP round
    # trips against slow endpoints dominates the wall clock otherwise.
    tasks: list[tuple[str, object]] = []
    for kind, tokens in (("greenhouse", config_module.GREENHOUSE_BOARDS),
                         ("lever", config_module.LEVER_BOARDS),
                         ("ashby", config_module.ASHBY_BOARDS)):
        if not tokens:
            notes.append(f"{kind}: no boards configured "
                         f"(add tokens to {kind.upper()}_BOARDS in config.py)")
            continue
        for token in tokens:
            tasks.append((f"{kind}:{token}",
                          lambda k=kind, t=token: ats_boards.adapter(k)(t)))

    if config_module.RSS_FEEDS:
        for url in config_module.RSS_FEEDS:
            tasks.append((f"rss {url}", lambda u=url: rss.fetch_feed(u)))
    else:
        notes.append("rss: no feeds configured (add to RSS_FEEDS in config.py)")

    if tasks:
        import concurrent.futures

        workers = min(getattr(config_module, "DISCOVER_WORKERS", 8), len(tasks))
        with concurrent.futures.ThreadPoolExecutor(workers) as pool:
            futures = {pool.submit(fn): label for label, fn in tasks}
            for future in concurrent.futures.as_completed(futures):
                label = futures[future]
                try:
                    found = future.result()
                    postings += found
                    notes.append(f"{label}: {len(found)} posting(s)")
                except Exception as exc:  # noqa: BLE001 - surfaced as a note
                    notes.append(f"{label} failed: {exc}")

    notes.sort()
    return postings, notes
