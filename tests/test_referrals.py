from jobfinder import referrals


CSV = """name,company,team,function,source,req_id
Asha,Stripe,Payments,engineering,vit_alumni,
Bhuvan,Stripe,Internal Systems,engineering,ibm_alumni,SWE-99
Chandra,Okta,Identity,engineering,vit_alumni,
Divya,Stripe,Marketing,marketing,vit_alumni,
"""


class Job:
    company = "Stripe"
    title = "Software Engineer, Internal Systems"
    url = "https://x/SWE-99"
    req_id = "SWE-99"


def _dir(tmp_path):
    (tmp_path / "contacts.csv").write_text(CSV, encoding="utf-8")
    return tmp_path


def test_same_req_ranks_above_same_company(tmp_path):
    ranked = referrals.rank(referrals.load_contacts(_dir(tmp_path)), Job())
    assert ranked[0][0].name == "Bhuvan"          # matches req_id exactly


def test_other_companies_are_excluded(tmp_path):
    ranked = referrals.rank(referrals.load_contacts(_dir(tmp_path)), Job())
    assert "Chandra" not in [c.name for c, _, _ in ranked]


def test_same_company_wrong_function_ranks_last(tmp_path):
    ranked = referrals.rank(referrals.load_contacts(_dir(tmp_path)), Job())
    assert ranked[-1][0].name == "Divya"


def test_every_result_carries_a_stated_reason(tmp_path):
    for _, score, reason in referrals.rank(
            referrals.load_contacts(_dir(tmp_path)), Job()):
        assert reason and isinstance(score, float)


def test_missing_directory_returns_empty(tmp_path):
    assert referrals.load_contacts(tmp_path / "absent") == []


def test_limit_is_honoured(tmp_path):
    assert len(referrals.rank(referrals.load_contacts(_dir(tmp_path)),
                              Job(), limit=1)) == 1


# --- Coverage the plan's six tests do not reach -----------------------------
# Tier 2 (team overlap, 70) is masked in every test above: Bhuvan is the only
# team match and his exact req_id puts him in tier 1 first. The other three
# cover the real JobPosting shape and the privacy boundary.


def test_team_overlap_outranks_same_company_engineering():
    """Tier 2 in isolation - no req id anywhere, so the ladder must fall to it."""
    contacts = [
        referrals.Contact("Asha", "Stripe", "Payments", "engineering",
                          "vit_alumni", ""),
        referrals.Contact("Esha", "Stripe", "Internal Systems", "engineering",
                          "req_team_page", ""),
    ]

    class NoReqJob:
        company = "Stripe"
        title = "Software Engineer, Internal Systems"
        url = "https://x/apply"

    ranked = referrals.rank(contacts, NoReqJob())
    assert [c.name for c, _, _ in ranked] == ["Esha", "Asha"]
    assert ranked[0][1] == 70.0 and ranked[1][1] == 40.0


def test_legal_suffix_noise_does_not_break_the_company_match():
    """"Stripe" on the req must match "Stripe Inc" in a hand-typed CSV."""
    contacts = [referrals.Contact("Bhuvan", "Stripe Inc", "Internal Systems",
                                  "engineering", "ibm_alumni", "SWE-99")]
    assert referrals.rank(contacts, Job())[0][0].name == "Bhuvan"


def test_req_id_falls_back_to_the_apply_url():
    """JobPosting carries no req_id field, so tier 1 reads the URL tail.

    Without this the highest-value tier could never fire in production, since
    every real caller passes a discover.base.JobPosting.
    """
    from jobfinder.discover.base import JobPosting

    contacts = [
        referrals.Contact("Asha", "Stripe", "Payments", "engineering",
                          "vit_alumni", ""),
        referrals.Contact("Bhuvan", "Stripe", "Ops", "operations",
                          "ibm_alumni", "SWE-99"),
    ]
    job = JobPosting(source="workday:stripe", company="Stripe",
                     title="Software Engineer",
                     url="https://stripe.wd5.myworkdayjobs.com/job/SWE-99")

    ranked = referrals.rank(contacts, job)
    assert ranked[0][0].name == "Bhuvan" and ranked[0][1] == 100.0


def test_module_never_touches_the_database():
    """Load-bearing privacy guard, not a style check.

    DPDP Act 2023 s.3(c)(ii)(A) exempts only data the data principal
    themselves made public, so an employer-published recruiter name is not
    exempt. Contacts stay in local gitignored CSVs; persisting one would pull
    the whole tool into the Act's scope. If a future change imports the store
    here, this test is the thing that objects.
    """
    import ast
    import inspect

    imported = set()
    for node in ast.walk(ast.parse(inspect.getsource(referrals))):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.add(node.module or "")
            imported.update(f"{node.module or ''}.{alias.name}"
                            for alias in node.names)

    assert not [name for name in imported
                if "store" in name or "sqlite" in name], imported
    assert not hasattr(referrals, "store")
    assert not any(name.startswith(("save", "persist", "write", "insert"))
                   for name in dir(referrals))


class TestJobAccessStyles:
    """A job reaches rank() as a dataclass OR as a sqlite3.Row.

    JobPosting uses attributes; store.get_job returns a sqlite3.Row, which
    supports subscripting and has no attribute access at all. rank() originally
    read the job with a bare getattr, so every Row silently yielded "" and the
    company filter matched nothing - `jf referrals <id>` reported "no contacts"
    against a CSV that plainly had them. These pin both styles.
    """

    CSV = ("name,company,team,function,source,req_id\n"
           "Asha,Stripe,Internal Systems,engineering,vit_alumni,\n"
           "Chandra,Okta,Identity,engineering,vit_alumni,\n")

    def _contacts(self, tmp_path):
        (tmp_path / "c.csv").write_text(self.CSV, encoding="utf-8")
        return referrals.load_contacts(tmp_path)

    def test_ranks_a_sqlite3_row(self, tmp_path):
        import sqlite3
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.execute("CREATE TABLE jobs (company TEXT, title TEXT, url TEXT, "
                     "req_id TEXT)")
        conn.execute("INSERT INTO jobs VALUES (?,?,?,?)",
                     ("Stripe", "Software Engineer, Internal Systems",
                      "https://boards.greenhouse.io/stripe/jobs/SWE-99", ""))
        row = conn.execute("SELECT * FROM jobs").fetchone()
        ranked = referrals.rank(self._contacts(tmp_path), row)
        assert [c.name for c, _, _ in ranked] == ["Asha"]

    def test_ranks_a_real_jobposting(self, tmp_path):
        from jobfinder.discover.base import JobPosting
        job = JobPosting(source="greenhouse:stripe", company="Stripe",
                         title="Software Engineer, Internal Systems",
                         url="https://x/jobs/SWE-99")
        ranked = referrals.rank(self._contacts(tmp_path), job)
        assert [c.name for c, _, _ in ranked] == ["Asha"]

    def test_explicit_req_id_beats_the_url_fallback(self, tmp_path):
        from jobfinder.discover.base import JobPosting
        (tmp_path / "c.csv").write_text(
            "name,company,team,function,source,req_id\n"
            "Named,Stripe,Other Team,engineering,ibm_alumni,REF-42\n",
            encoding="utf-8")
        job = JobPosting(source="workday:stripe", company="Stripe",
                         title="Software Engineer", url="https://x/jobs/SWE-99",
                         req_id="REF42")
        contact, score, _ = referrals.rank(
            referrals.load_contacts(tmp_path), job)[0]
        assert contact.name == "Named"
        assert score == referrals.SAME_REQ
