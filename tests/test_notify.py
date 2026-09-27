import sqlite3

import pytest
from jobfinder import notify, report


class Cfg:
    TELEGRAM_BOT_TOKEN = "t"
    TELEGRAM_CHAT_ID = "c"


def _row(company, title, location, url="https://x", reasons="eligible"):
    return {"company": company, "title": title, "location": location,
            "url": url, "eligibility_reasons": reasons, "fit_score": 72.0}


def test_digest_puts_eligible_first_and_eyeball_second():
    text = notify.format_digest(
        [_row("Visa", "Software Engineer", "IN - Bengaluru")],
        [_row("Stripe", "Software Engineer", "Bangalore")],
        when="2026-09-28")
    assert text.index("Visa") < text.index("Stripe")
    assert "1" in text


def test_digest_with_nothing_eligible_says_so_plainly():
    text = notify.format_digest([], [], when="2026-09-28")
    assert "no" in text.lower()
    # An eligible req is a rare event - Visa had 1 of 45. An empty day is the
    # normal case and must not read as a failure.


def test_digest_never_dumps_the_whole_board():
    many = [_row(f"C{i}", "Software Engineer", "Bengaluru") for i in range(200)]
    text = notify.format_digest(many, [], when="2026-09-28")
    assert len(text) < 4096          # Telegram's hard message limit
    assert "200" in text             # but the true count is still stated


def test_unconfigured_send_is_false_not_an_exception():
    class Empty:
        TELEGRAM_BOT_TOKEN = ""
        TELEGRAM_CHAT_ID = ""
    assert notify.configured(Empty()) is False
    assert notify.send("hi", Empty()) is False


def test_send_failure_returns_false_and_never_raises(monkeypatch):
    def boom(*a, **kw):
        raise RuntimeError("network down")
    monkeypatch.setattr(notify, "_post", boom)
    assert notify.send("hi", Cfg()) is False


# ── rows arrive as sqlite3.Row, not objects ──────────────────────────────────
def test_digest_reads_sqlite_rows_by_key():
    # store.list_by_eligibility returns sqlite3.Row. Attribute access on one
    # raises AttributeError, so the formatter must index with [].
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT 'Visa' AS company, 'Software Engineer' AS title, "
        "'IN - Bengaluru' AS location, 'https://x' AS url, "
        "'degree-substitutable' AS eligibility_reasons, "
        "72.0 AS fit_score").fetchone()
    text = notify.format_digest([row], [], when="2026-09-28")
    assert "Visa" in text
    assert "degree-substitutable" in text


def test_digest_tolerates_a_row_missing_optional_keys():
    text = notify.format_digest([{"company": "Visa", "title": "SDE"}], [],
                                when="2026-09-28")
    assert "Visa" in text


def test_truncated_digest_says_how_many_it_left_out():
    many = [_row(f"C{i}", "Software Engineer", "Bengaluru") for i in range(200)]
    text = notify.format_digest(many, [], when="2026-09-28")
    assert "more" in text.lower()
    assert len(text) <= 4096


def test_eyeball_section_is_also_capped():
    many = [_row(f"C{i}", "Software Engineer", "Bengaluru") for i in range(300)]
    text = notify.format_digest(many[:150], many[150:], when="2026-09-28")
    assert len(text) <= 4096
    assert "150" in text            # both true totals stated
    assert "eyeball" in text.lower()


def test_send_returns_true_when_telegram_accepts(monkeypatch):
    seen = {}

    def fake_post(url, payload):
        seen["url"], seen["payload"] = url, payload
        return True

    monkeypatch.setattr(notify, "_post", fake_post)
    assert notify.send("hi", Cfg()) is True
    assert seen["url"].endswith("/bott/sendMessage")
    assert seen["payload"]["chat_id"] == "c"
    assert seen["payload"]["text"] == "hi"


def test_configured_is_false_when_a_config_has_no_telegram_keys():
    # config.py does not carry the Telegram keys yet - that is Task 10's step.
    # An absent attribute must read as unconfigured, not blow up.
    class Bare:
        pass
    assert notify.configured(Bare()) is False
    assert notify.send("hi", Bare()) is False


# ── report tables (plain dicts, so this is a unit test) ──────────────────────
def test_channel_table_makes_the_referral_gap_visible():
    rows = [{"channel": "referral", "sent": 3, "responded": 2, "interviews": 1},
            {"channel": "cold_apply", "sent": 40, "responded": 1,
             "interviews": 0}]
    text = report.channel_table(rows)
    assert "referral" in text and "cold_apply" in text
    assert "40" in text
    # Raw counts alone hide the 6.4%-vs-0.18% gap; the rate has to be shown.
    assert "66.7%" in text


def test_channel_table_never_divides_by_zero():
    text = report.channel_table([{"channel": "unknown", "sent": 0,
                                  "responded": 0, "interviews": 0}])
    assert "unknown" in text


def test_channel_table_with_no_rows_is_not_an_error():
    assert report.channel_table([]).strip()


def test_latency_table_labels_the_buckets_in_words():
    text = report.latency_table([{"bucket": "knockout", "n": 4},
                                 {"bucket": "human", "n": 1},
                                 {"bucket": "silence", "n": 22}])
    assert "an ATS form answer" in text
    assert "someone read it" in text
    assert "queue filtering" in text
    assert text.index("knockout") < text.index("human") < text.index("silence")


def test_latency_table_shows_a_bucket_the_store_did_not_return():
    # A missing bucket means zero, not missing data.
    text = report.latency_table([{"bucket": "silence", "n": 3}])
    assert "knockout" in text
    assert "human" in text
