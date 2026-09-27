"""SQLite tracker. The local file is the source of truth.

This is what makes the two halves one app: a job discovered by `jf find` keeps
its JD and its extracted keywords, so `jf apply` needs no copy-paste, and the
applications table records what was actually sent with what keyword coverage.
Over enough applications that answers whether coverage correlates with replies.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    fingerprint   TEXT UNIQUE NOT NULL,
    source        TEXT NOT NULL,
    company       TEXT NOT NULL,
    title         TEXT NOT NULL,
    location      TEXT,
    url           TEXT,
    description   TEXT,
    posted_at     TEXT,
    fit_score     REAL,
    fit_reasons   TEXT,
    status        TEXT NOT NULL DEFAULT 'new',
    first_seen    TEXT NOT NULL,
    last_seen     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS applications (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id         INTEGER REFERENCES jobs(id),
    company        TEXT NOT NULL,
    role           TEXT NOT NULL,
    pdf_path       TEXT,
    tex_path       TEXT,
    subject        TEXT,
    keywords       TEXT,
    ats_coverage   REAL,
    page_count     INTEGER,
    guard_report   TEXT,
    provider       TEXT,
    model          TEXT,
    input_tokens   INTEGER,
    output_tokens  INTEGER,
    outcome        TEXT NOT NULL DEFAULT 'prepared',
    created_at     TEXT NOT NULL,
    updated_at     TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_jobs_status    ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_fit       ON jobs(fit_score DESC);
CREATE INDEX IF NOT EXISTS idx_apps_job       ON applications(job_id);
CREATE INDEX IF NOT EXISTS idx_apps_outcome   ON applications(outcome);
"""

# Application lifecycle. 'prepared' means a PDF exists but nothing was sent.
OUTCOMES = ("prepared", "applied", "screen", "interview", "offer",
            "rejected", "ghosted", "withdrawn")


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect(db_path: str | Path | None = None) -> sqlite3.Connection:
    path = Path(db_path or config.DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


@contextmanager
def session(db_path: str | Path | None = None):
    conn = connect(db_path)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


# ── Jobs ─────────────────────────────────────────────────────────────────────
def upsert_job(conn: sqlite3.Connection, job) -> tuple[int, bool]:
    """Insert or refresh a posting. Returns (job_id, is_new)."""
    stamp = now()
    existing = conn.execute(
        "SELECT id FROM jobs WHERE fingerprint = ?", (job.fingerprint,)
    ).fetchone()

    if existing:
        # company, title and location are refreshed rather than preserved: the
        # fingerprint normalises them, so "veeva" and "Veeva" collapse to the
        # same row and the stored display name would otherwise stay whatever
        # was seen first. Same for fit_reasons, which change when the scoring
        # rules change.
        conn.execute(
            """UPDATE jobs SET last_seen = ?, url = COALESCE(?, url),
               company = ?, title = ?, location = ?,
               description = COALESCE(NULLIF(?, ''), description),
               fit_score = COALESCE(?, fit_score),
               fit_reasons = COALESCE(?, fit_reasons)
               WHERE id = ?""",
            (stamp, job.url, job.company, job.title, job.location,
             job.description, job.fit_score,
             json.dumps(job.fit_reasons) if job.fit_reasons else None,
             existing["id"]),
        )
        return existing["id"], False

    cursor = conn.execute(
        """INSERT INTO jobs (fingerprint, source, company, title, location, url,
                             description, posted_at, fit_score, fit_reasons,
                             first_seen, last_seen)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (job.fingerprint, job.source, job.company, job.title, job.location,
         job.url, job.description, job.posted_at, job.fit_score,
         json.dumps(job.fit_reasons) if job.fit_reasons else None,
         stamp, stamp),
    )
    return cursor.lastrowid, True


def get_job(conn: sqlite3.Connection, job_id: int) -> sqlite3.Row | None:
    return conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()


def list_jobs(conn, status: str | None = None, limit: int = 50,
              min_score: float | None = None) -> list[sqlite3.Row]:
    query = "SELECT * FROM jobs WHERE 1=1"
    params: list = []
    if status:
        query += " AND status = ?"
        params.append(status)
    if min_score is not None:
        query += " AND fit_score >= ?"
        params.append(min_score)
    query += " ORDER BY fit_score DESC NULLS LAST, last_seen DESC LIMIT ?"
    params.append(limit)
    return conn.execute(query, params).fetchall()


def set_job_status(conn, job_id: int, status: str) -> None:
    conn.execute("UPDATE jobs SET status = ?, last_seen = ? WHERE id = ?",
                 (status, now(), job_id))


# ── Applications ─────────────────────────────────────────────────────────────
def record_application(conn, **fields) -> int:
    fields.setdefault("outcome", "prepared")
    keywords = fields.get("keywords")
    if isinstance(keywords, (list, tuple)):
        fields["keywords"] = json.dumps(list(keywords))
    report = fields.get("guard_report")
    if isinstance(report, (dict, list)):
        fields["guard_report"] = json.dumps(report)

    stamp = now()
    fields["created_at"] = stamp
    fields["updated_at"] = stamp

    columns = ", ".join(fields)
    holders = ", ".join("?" for _ in fields)
    cursor = conn.execute(
        f"INSERT INTO applications ({columns}) VALUES ({holders})",
        list(fields.values()),
    )
    return cursor.lastrowid


def set_outcome(conn, application_id: int, outcome: str) -> None:
    if outcome not in OUTCOMES:
        raise ValueError(f"outcome must be one of {OUTCOMES}")
    conn.execute(
        "UPDATE applications SET outcome = ?, updated_at = ? WHERE id = ?",
        (outcome, now(), application_id),
    )


def list_applications(conn, limit: int = 100) -> list[sqlite3.Row]:
    return conn.execute(
        """SELECT a.*, j.url AS job_url, j.title AS job_title
           FROM applications a LEFT JOIN jobs j ON j.id = a.job_id
           ORDER BY a.created_at DESC LIMIT ?""", (limit,)
    ).fetchall()


# ── Market signal ────────────────────────────────────────────────────────────
def keyword_frequency(conn, limit: int = 40) -> list[tuple[str, int]]:
    """Which keywords the target market asks for most, across every JD seen.

    Deterministic, free, and only possible because discovery and tailoring
    share one store — this is the payoff for merging the two halves.
    """
    counts: dict[str, int] = {}
    for row in conn.execute("SELECT keywords FROM applications "
                            "WHERE keywords IS NOT NULL"):
        try:
            for keyword in json.loads(row["keywords"]):
                key = keyword.strip().lower()
                if key:
                    counts[key] = counts.get(key, 0) + 1
        except (json.JSONDecodeError, TypeError):
            continue
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]


def coverage_by_outcome(conn) -> list[sqlite3.Row]:
    """Mean ATS coverage grouped by outcome — the feedback loop."""
    return conn.execute(
        """SELECT outcome, COUNT(*) AS n, ROUND(AVG(ats_coverage), 1) AS avg_cov
           FROM applications WHERE ats_coverage IS NOT NULL
           GROUP BY outcome ORDER BY n DESC"""
    ).fetchall()
