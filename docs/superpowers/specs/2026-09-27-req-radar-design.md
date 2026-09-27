# Req Radar — design

**Date:** 2026-09-27
**Extends:** the existing `job finder` engine (450 passing tests)
**Phase:** 1 of 2. Phase 2 (deployed dashboard) is sketched at the end, not specified here.

---

## 1. Why this exists, and why it is not what was originally asked for

The original request was a website that automates job search, resume tailoring and
job applications. Six research agents, all verifying against live endpoints,
found that the premise was wrong in a way that changes the build.

**The binding constraint is requisition scarcity at Rahul's level — not tailoring
quality, not application throughput, not channel.** First-party job-API pulls,
26–27 Sep 2026:

| Company (India) | Open eng reqs | Reqs at ≤1–2 YOE |
|---|---|---|
| Amazon India | 238 | 7 of the 100 most recent (69 of 100 want 3+ years) |
| Visa India | 45 | **1** |
| Atlassian India | 28 | **0** — lowest open IC rung is Backend SWE II |
| Salesforce India | sample all senior | **0** — Futureforce is US-only |
| JPMorgan India | lateral ladder starts at SE-**II** | **0** at SE-I |

A perfect application machine aimed at zero eligible requisitions produces zero
offers. So the system's job is **to find the rare eligible requisition within
hours of it appearing**, and to instrument which channel converts. Tailoring is
retained because it already exists and works, not because it is the lever.

Three supporting findings that shape the scope:

- **Auto-apply is a dead feature.** Measured: ~700 automated applications → 3
  interviews → 0 offers; 1,283 applications over 78 days → 6–7 interviews
  (<1%); LazyApply's own 892-application test → **0 successful submissions on
  Workday and 0 on Taleo**. Indeed shipped auto-submit in July 2026, killed it
  four weeks later after employer pushback, and banned third-party automation
  in its ToS on 17 July 2026. Both of the most-starred open-source job agents
  (15.7k★, 9.1k★) deliberately refuse to auto-submit.
- **Channel dominates.** Ashby, 38M+ applications: warm referral **6.4%**
  application→offer, being sourced **1.5%**, cold apply and LinkedIn Easy Apply
  **0.18%**. Referrals are ~1% of applications and ~17% of hires.
  Title proximity is the second-largest lever: **22%** screen rate when the most
  recent title is within one level of the JD's, **4%** at 2+ levels off.
- **PDF metadata keywords are inert.** Apache Tika's `PDFParser` routes
  DocInfo/XMP into a `Metadata` map and body text into the `ContentHandler` —
  structurally disjoint. Verified empirically: sentinel strings written to
  `/Keywords` are present in the file bytes and absent from both pypdf and
  poppler extraction. The current tool's metadata keyword injection buys
  nothing and leaves a keyword-stuffing signature.

### Constraints taken as fixed

- **IBM India enforces a 90-day notice period** for joiners on/after 18 Jul 2022,
  irrespective of probation. Rahul joined Nov 2025. Buyout is at IBM's option and
  is routinely refused. **Therefore the goal is a signed written offer letter by
  30 Nov 2026, with a Feb–Mar 2027 start.** "Joined by November" is not
  achievable at any company on the target list.
- Single user (Rahul), deployed, with his own login. Not multi-tenant.
- Personal Anthropic API key. The expired IBM ICA key is not used — it is a work
  credential on a budget he already finds too low.
- **Assisted apply only.** The system never submits an application.

---

## 2. Architecture principle

The pattern Rahul has already proven (it moved him from #62 to #17 at HackerRank
Orchestrate), applied literally:

> **A bounded LLM that *selects* or *classifies*, over a deterministic core that
> *computes* every value, behind an explicit output verifier.**

Concretely, in this system:

- The LLM's **only** job is to map a free-text qualifications block to one label
  from a closed enum. It returns a label and nothing else.
- Python computes every number: years of experience, title level, proximity
  delta, fit score, keyword coverage, response latency.
- The LLM never influences control flow. A classification failure resolves to
  `UNKNOWN`, which routes to a human-review bucket — never to a guess.
- A verifier decides what surfaces, from deterministic inputs only.

This is also the direct answer to the documented failure mode of every commercial
tool in this category: LazyApply answered "Yes" to *needs H-1B sponsorship* for a
US citizen across a whole batch; Massive leaked its own prompt into a live
application; Careerflow transposed a graduation year 2015 → 2025. Every one of
those is delegated judgement. Field values here come from typed config, never
from generation.

---

## 3. Components

### 3.1 New discovery adapters — `jobfinder/discover/`

Existing adapters (`adzuna.py`, `ats_boards.py`, `rss.py`, `manual.py`) are
unchanged. Six new ones. Every endpoint below was verified live during research.

| Module | Platform | Endpoint shape |
|---|---|---|
| `workday.py` | Workday CXS | `POST {tenant}.{shard}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs` |
| `oracle_hcm.py` | Oracle Cloud HCM | `GET {host}/hcmRestApi/resources/latest/recruitingCEJobRequisitions?...finder=findReqs;siteNumber=CX_####` |
| `internal_boards.py` | Amazon, Apple, Atlassian, AMD | four bespoke fetchers, one file |
| `careerjet.py` | Careerjet v4 | `GET search.api.careerjet.net/v4/query` (HTTP Basic, key as username) |
| `unstop.py` | Unstop | `GET unstop.com/api/public/opportunity/search-result` |
| `board_registry.py` | — | not a fetcher; loads `data/targets/ats_map.json` and expands it into board tokens for the existing `ats_boards.py` |

Verified tenants to seed:

```
Workday      visa.wd5/Visa                      65 Bengaluru
             salesforce.wd12/External_Career_Site  1,522 total (also Slack,
                                                   Tableau, Heroku, Mulesoft,
                                                   Futureforce as sibling sites)
             target.wd5/targetcareers           64 Bangalore
             shell.wd3/ShellCareers             26
             philips.wd3/jobs-and-careers       40 Bangalore
Oracle HCM   jpmc.fa.oraclecloud.com  CX_1001   1,666 reqs
             egug.fa.us2.oraclecloud.com CX_1   155 (American Express)
Internal     amazon.jobs/en/search.json         242 SDE Bengaluru
             POST jobs.apple.com/api/v1/search  5,476 records
             atlassian.com/endpoint/careers/listings  1.9 MB full dump
             careers.amd.com/api/jobs (Phenom)  103 Bengaluru
```

**Workday tenant discovery.** Tenant, shard and site slug are each independently
unguessable, which is what has historically made Workday intractable. The
solution: `GET {tenant}.{shard}.myworkdayjobs.com/robots.txt` lists every site
slug on its `Sitemap:` lines. Shard sweep is `wd1,wd2,wd3,wd5,wd10,wd12,wd101,
wd103,wd105,wd108`. **HTTP 200 = hit, 422 = miss** (confirmed against a bogus
tenant control, which also returned 422). This is how Visa's two sites were
found.

**Oracle HCM discovery.** Grep the careers page for
`oraclecloud.com/hcmUI/CandidateExperience/.../sites/CX_####`. The host usually
differs from the vanity domain — `careers.americanexpress.com` 302s to
`egug.fa.us2.oraclecloud.com`.

**Refused sources.** Each is a named constant in `discover/__init__.py` carrying
its reason, so the choice stays explicit and reviewable rather than becoming an
unexplained gap:

| Source | Reason |
|---|---|
| LinkedIn | User Agreement §8.2 prohibits automated access. It is also the account the job search itself depends on; restriction is automated and arrives without warning. |
| Naukri | `robots.txt` sets `Disallow: /` specifically for `claudebot`, `Claude-User`, `Claude-SearchBot`. Also recaptcha-gated behind a one-time-use `nkparam` frontend token. |
| Instahyre | ToS forbids exactly this, verbatim, despite a permissive `robots.txt`. robots.txt is not permission. |
| Uber | `403 "Missing csrf token."` — a CSRF gate is a real access control. |
| Remote-first boards (RemoteOK, Remotive, Himalayas, Arbeitnow, Jobicy, Jobspresso, WeWorkRemotely) | Measured India coverage is effectively zero: RemoteOK 1 of 99, Remotive 18 jobs total with filters ignored, Himalayas 0 of 20, Arbeitnow 0 of 286, Jobicy absent from all 55 geo slugs, Jobspresso's feed dead since Oct 2020. Integration effort with no return. |

### 3.2 Company universe — `data/targets/`

Built and verified already (research tooling, `bin/probe_ats.py`):

- `companies.json` — **331 unique companies** parsed and deduped from the five
  supplied PDFs.
- `ats_map.json` — **93 verified boards**, of which **41 carry India roles**
  totalling **800**. Structure is `{verified, rejected, unresolved}`.

**Board identity verification is mandatory and part of the contract.** ATS slugs
frequently do not match company names. The first probe run produced exactly one
false positive: Greenhouse slug `linkedin` resolves to *"LI Test Company"*, a
sandbox board with 53 junk postings. Every candidate board must have its
Greenhouse `/v1/boards/{slug}` `name` (or Ashby job URL) checked against the
expected company before being admitted, and rejections are recorded with their
reason rather than dropped.

Net coverage change: **292 → 775 India roles** reachable (2.7×). 28 boards are
new, contributing +483 India roles. The largest are Okta (98), Zscaler (68),
NiCE (35), Rubrik (33), Roku (32), Appian (30).

The 237 unresolved companies are not failures — they are the
Workday/Oracle/iCIMS/SuccessFactors/internal population handled by §3.1, plus
list noise (Bitbucket is a product, not an employer; Slack/Tableau/MuleSoft/
Heroku are Salesforce site slugs).

### 3.3 The eligibility gate — `jobfinder/eligibility.py`

The actual new capability. Four steps, only one of which involves a model.

**Step 1 — deterministic YOE extraction.** Regex the qualifications block:

- `(\d+)\+?\s*(?:to|–|-)?\s*(\d+)?\s*years?` → minimum years required.
- Degree-substitution patterns (`Bachelor's degree, OR 3+ years of relevant
  work experience`) are recognised as **satisfiable by the degree** and
  therefore eligible. This exact pattern is what makes Visa REF088653W reachable
  despite a "3+ years" string appearing in it.
- Explicit early-career phrases (`new grad`, `0-2 years`, `entry level`,
  `fresher`, `university graduate`) short-circuit to eligible.
  **`1+ year` is deliberately NOT on that list.** Amazon's wording is "1+ years
  of **non-internship professional** software development experience", which a
  fresher genuinely does not satisfy; it must go through the normal numeric
  comparison in Step 3.5, where the graduation-basis count decides it. Treating
  it as a short-circuit would put Amazon SDE-1 requisitions in the digest months
  before he qualifies.

**Step 2 — bounded LLM classification.** Runs *only* when Step 1 finds no
signal. Input is the qualifications block alone — not the whole JD, not the
resume. Output is exactly one token from:

```
NEW_GRAD | ZERO_TO_TWO | TWO_TO_FOUR | FOUR_PLUS | SENIOR | UNKNOWN
```

Any response outside the enum, any parse failure, any API error → `UNKNOWN`.

**Step 3 — deterministic title proximity.** Encodes the 22%-vs-4% finding.

```
level 1    : I, 1, Associate, Junior, Graduate, Trainee
level 1.5  : bare "Software Engineer" / "Developer" with no level token
level 2    : II, 2, Intermediate
level 3    : Senior, Sr, Sr., III, 3
level 4    : Staff, Principal, Lead, Distinguished, Architect
level 5    : Manager, Director, Head, VP
```

Rahul's current level is **1**. Eligible iff `target_level - current_level <= 1`,
i.e. levels 1, 1.5 and 2 pass; Senior and above are rejected. This is what stops
Databricks' twelve Senior Bengaluru reqs from crowding the list.

**Step 3.5 — deterministic comparison against his own experience.** Steps 1 and 2
describe what the *requisition* demands; this step decides whether he clears it.
Both sides are computed in Python, never by the model.

```
candidate_yoe        = months_between(years_experience_start, today) / 12
candidate_yoe_grad   = months_between(graduation_year-06-01, today) / 12
```

Two figures because employers count differently — **Amazon counts from
graduation**, so its "1+ years of non-internship professional software
development" is satisfied earlier than a strict employment-start count would
suggest. The gate uses `candidate_yoe_grad` for sources flagged
`counts_from_graduation` in the adapter, and `candidate_yoe` otherwise.

Eligible on YOE iff **any** of:

- `required_min_years <= candidate_yoe` (for the applicable counting basis), or
- the requisition is degree-substitutable (Step 1 found a `degree OR N years`
  pattern) — the degree satisfies it regardless of `N`, or
- the Step 2 label is `NEW_GRAD` or `ZERO_TO_TWO`

A `TWO_TO_FOUR` label is eligible only if `candidate_yoe >= 2`; `FOUR_PLUS` and
`SENIOR` are always rejected. As of 2026-09-27 `candidate_yoe` is ~0.9 and
`candidate_yoe_grad` is ~1.3, so both figures are recomputed at runtime and
never hardcoded — the eligible set legitimately widens as time passes.

**Step 4 — verifier.** A requisition surfaces iff **all** hold:

- YOE eligible (Step 3.5)
- title proximity `<= 1` (Step 3)
- location is India or genuinely unrestricted-remote (reuse the existing
  `_remote_region` logic, which already correctly rejects "Remote — United
  States")
- not a fixed-term contract, unless `allow_ftc` is set. Detected
  deterministically by matching `fixed term`, `fixed-term`, `(FTC)`, `\bFTC\b`,
  `contract role`, `contractual` in title or description — Amazon posts SDE-1
  (FTC) requisitions that read as fully eligible but are contract roles.

Output is one of three buckets, and **every** requisition lands in exactly one:

| Bucket | Meaning |
|---|---|
| `eligible` | passed all four checks → goes in the digest |
| `needs_eyeball` | any `UNKNOWN`, or a conflict between signals → short separate list |
| `rejected` | with the specific failing check recorded |

Nothing is silently dropped and nothing is silently included. `UNKNOWN` never
becomes a guess in either direction.

**Config**, in `jobfinder.yml`:

```yaml
eligibility:
  current_title_level: 1
  max_level_gap: 1
  years_experience_start: 2025-11-01   # IBM start; months computed at runtime
  graduation_year: 2025                # Amazon counts YOE from graduation
  allow_ftc: false
```

Both date fields are inputs to a runtime computation, never a stored YOE number.
A hardcoded "0.9 years" would silently go stale and start rejecting requisitions
he has become eligible for.

### 3.4 Scoring config fix — `jobfinder/config.py` + `jobfinder.yml`

A verified defect, not a hypothetical. Running `jf find` today ranks these top:

```
87  Veeva  Associate Software Engineer - Test Automation     Hyderabad
84  Veeva  Associate Software Engineer - Release Engineer    Hyderabad
84  Veeva  Software Engineer - Automation Platform           Hyderabad
```

Cause: `avoid_titles` contains `qa analyst` but not `test automation`; and
`JUNIOR_SIGNALS` contains `associate`, granting **+12**. So a QA role scores as
an ideal early-career match. The tool is optimising for the career direction
Rahul is explicitly trying to leave.

Fix:

- Add to `avoid_titles`: `test automation`, `sdet`, `test engineer`,
  `quality engineer`, `quality assurance`, `release engineer`,
  `automation engineer`, `automation platform`.
- Suppress the `associate` early-career bonus when the title also carries a QA
  token. The two signals together are the failure, not either alone.

### 3.5 Notification — `jobfinder/notify.py`

An eligible requisition is a rare event (Visa: 1 of 45). Latency must be hours,
not "next time I open the tool".

- **Telegram bot** is the default channel: no SMTP configuration, free, instant
  phone push, ~20 lines. Email via SMTP is the fallback. *(Assumption — this was
  recommended and not contradicted; it is a one-line config change.)*
- **Immediate alert** when a newly-seen requisition lands in `eligible`.
- **Daily digest**, one message: `eligible` first, then the short
  `needs_eyeball` list. Never the full board dump — that reproduces exactly the
  problem this design exists to solve.
- Digest scheduled for **08:30 IST**. Peak recruiter activity on Indian portals
  is 9–11 AM IST, so the digest should land before it.
- Dedup against `jobs.fingerprint`, which already exists and is already tested.

### 3.6 Pipeline instrumentation — extends `jobfinder/report.py` + `store.py`

Add to the `applications` table: `channel`, `applied_at`, `first_response_at`,
`response_kind`, `resume_version`.

The diagnostic that makes this worth the effort — **response latency reveals the
rejection mechanism**:

| Time to response | Mechanism |
|---|---|
| Minutes | ATS **form-answer knockout** — a field value, not the resume |
| Days | A human actually read it |
| Silence | Queue filtering |

This converts "I'm being ghosted" into "channel X is knocking me out on a form
field", which is the difference between killing a dead channel in week 2 versus
week 8. Inside a 9-week window that is the whole game.

`jf pipeline --by-channel` reports application→response→interview by channel, so
the 6.4%-vs-0.18% referral gap becomes visible in his own data rather than only
in Ashby's.

### 3.7 Referral ranking — `jobfinder/referrals.py`

Deterministic join. No message generation.

**Input:** three hand-exported CSVs (`data/referrals/`): VIT alumni at target
companies, IBM alumni now at target companies, and people named on a specific
requisition's team page. Export is manual and stays manual — it is a one-off
per company, and automating LinkedIn is the one thing guaranteed to cost him the
account his search depends on.

**Ranking:** same requisition > same team > same company + same function > same
company.

**Output:** `jf referrals <job_id>` → a ranked list of named people tied to that
live requisition.

**Explicitly not built:** outreach message drafting. Three people in the
r/developersIndia 2026 archive already shipped exactly that tool; the
most-upvoted reply was that cold emailing mostly does not work and the tool is
better as a resume project than a job strategy. The scarce input is a credible
reason to reply, which is content, not tooling.

**Privacy:** recruiter and referrer names live only in these local CSVs and are
never written to the jobs database or transmitted. See §6.

### 3.8 Resume corrections and a sixth guard

One-time fixes, plus one new guard.

**Metadata.** Strip `/Keywords` entirely, or restrict it to terms that appear in
the body text. Current state of `Naga_Sai_Rahul_Vudumula_Amazon_SDE_Resume.pdf`:
44 keywords, of which **10 appear nowhere in the visible text** — including
`Software Development Engineer`, `SDE`, `Distributed Systems`, `Microservices`
and four Amazon Leadership Principles. That is inert for ATS and reads as gaming
to any human looking at the parsed-text pane. Note this is the file the portfolio
serves as `public/resume.pdf` with a pinned SHA-256, so the fix requires a
deliberate re-selection and a verifier hash update.

Keep `/Title`, `/Author`, `/Creator`, `/Producer` — `/Title` is what a PDF viewer
shows in its tab, and overwriting `/Creator`/`/Producer` removes the `pdfTeX`
fingerprint. Both are legitimate reasons that do not depend on the ATS myth.

**LaTeX encoding.** `Rahul_Vudumula_Amazon_SDE_Resume.tex` has **no
`fontenc`** — it is on default OT1, the encoding that corrupts `fi`/`fl` on
extraction. Its current PDF happens to extract cleanly (`Certified` and
`Workflow` both verified present), so this is latent rather than live. Make it
deterministic across all four masters:

```latex
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\input glyphtounicode
\pdfgentounicode=1
```

Do **not** also load `cmap` — it writes the same PDF structures and the reader's
behaviour becomes undefined.

**New guard: `ats_parse`** (non-blocking, joins the existing five). Asserts:

1. Text layer present — `chars/page >= 250`
2. No ligature glyphs `U+FB00`–`U+FB06`
3. **~15 known literals round-trip** through extraction (employer names,
   `Certified`, `Workflow`, `Bengaluru`, `B.Tech`, key technologies). This is the
   **primary** test — the ligature check alone misses substitution and dropped-
   character corruption, which is how `RESUME_Rahul_Metadata_Enhanced.pdf` fails
   (`AEM`, `Bengaluru`, `B.Tech`, `LangChain` all absent from its text layer).
4. Email and phone present in the text layer, not only in a header/footer band
   or a link annotation
5. File < 2 MB (Greenhouse will not parse above 2.5 MB; SmartRecruiters caps
   uploads at 2 MB)
6. WARN when `/Keywords` holds terms absent from body text — the stuffing
   signature

Tables-used-for-layout is a documented Greenhouse parse-skip cause and all four
masters build the skills section with `tabular`. Extraction currently succeeds,
so this is recorded as a **known risk with a WARN**, not a blocking rewrite.

---

## 4. Data flow

```
 daily 08:00 IST (scheduled)
   │
   ├─ adapters fetch  ── 41 verified ATS boards + Workday tenants + Oracle HCM
   │                     + Amazon/Apple/Atlassian/AMD + Careerjet + Unstop
   │                     150–300 ms delay · honest UA · AMD crawl-delay 5
   │
   ├─ dedup by fingerprint                       (exists, tested)
   ├─ fit_score                                  (exists; config fixed §3.4)
   │
   ├─ ELIGIBILITY GATE                           (new, §3.3)
   │     Step 1   regex YOE from qualifications ──┐
   │     Step 2   LLM label, closed enum ─────────┤ (only if Step 1 silent)
   │     Step 3   title level from title tokens ──┤
   │     Step 3.5 compare vs computed candidate ──┤ (two counting bases)
   │     Step 4   verifier ───────────────────────┴─▶ eligible
   │                                                 | needs_eyeball
   │                                                 | rejected(reason)
   │
   ├─ notify  ── immediate on new eligible; 08:30 IST digest        (§3.5)
   │
   └─ [Rahul picks one]
         └─ jf apply <id>
              ├─ re-fetch full JD
              ├─ Call 1  keywords/subject          (exists)
              ├─ Call 2  tailored LaTeX            (exists)
              ├─ 5 existing guards + ats_parse     (§3.8)
              ├─ compile + metadata                (exists, corrected)
              └─ log channel + applied_at          (§3.6)
                   └─ later: first_response_at ─▶ latency diagnostic
```

---

## 5. Error handling

Every one of these was observed during research, not anticipated.

**Never validate on HTTP status alone:**

- **SmartRecruiters and Breezy return `200` with an empty result set for *any*
  slug**, including nonsense. This is why neither is probed at all.
- **Ashby returns `200 []` for both an unknown token and for rate-limiting.**
  Validate on job count.
- **Workday returns `422` for a bad tenant**, and `406` where wildcard DNS
  catches it. Neither is `404`.

**Platform-specific traps:**

- **Apple silently returns 0 results if the `format` key is omitted** from the
  POST body.
- **Careerjet *v1* `403`s without a `Referer` header, and is plaintext HTTP
  only.** Both are v1-specific. **v4 authenticates with HTTP Basic — the API key
  as username, an empty password — and needs no `Referer` at all.** Use v4. Do
  not bolt a `Referer` onto it; `locale_code=en_IN` is what scopes results to
  India, not the location string.
- **Rippling's `buildId` rotates on every deploy** — re-read it from the HTML
  each run.
- **Greenhouse `403`s if a body is attached to a GET.**
- **Workday's list payload carries no description** — only `title`,
  `externalPath`, `locationsText`, `postedOn`, `bulletFields`. Each requisition
  needs a second request for its JD, so fetch descriptions lazily, only for
  candidates that pass Steps 1 and 3. `postedOn` is a relative string
  ("Posted Today", "Posted 2 Days Ago") and must be resolved against fetch time.
- **India location strings are not normalisable by substring match.** Stripe's
  board alone spells Bangalore seven ways (`Bengaluru`, `Bangalore `,
  `India, Bangalore `, `IN - Bengaluru`, `IN-Bengaluru`, `Bengaluru, India`),
  274 distinct location strings overall. And naive search backfires: querying
  Salesforce for "Software Engineer India" returns **"Indiana - Indianapolis"**.
  A canonicalisation layer is required; `LIKE '%India%'` is not sufficient.

**Isolation and degradation:**

- Per-adapter isolation — a single `422`, `403` or timeout must not abort the
  run. The existing `jf boards` command already behaves correctly here and is
  the pattern to follow.
- LLM classification failure → `UNKNOWN` → `needs_eyeball`. Never a guess.
- Notification failure must not lose state: eligibility results are persisted
  before the digest is sent, so a failed send is retried rather than dropping
  requisitions.

---

## 6. Legal and privacy boundary

**Anchored on sources whose operators state in writing that this is permitted:**

- Greenhouse docs: *"Job Board data is publicly available, so authentication is
  not required for any GET endpoints."*
- Lever's own `postings-api` repo: *"These jobs may be scraped by third
  parties."*
- Workday `robots.txt`: `Allow:` on its career sites; `/wday/cxs/` not
  disallowed.
- Unstop `robots.txt`: `Allow: /api/public/*`, and it explicitly whitelists
  `Claude-Web` and `anthropic-ai`.
- AMD `robots.txt`: `Allow: /` with `crawl-delay: 5` (honoured).

**Operational hygiene, all of it load-bearing:**

- **Never create an account on a site being collected from.** This preserves the
  *Meta v. Bright Data* position — the court held that logged-off scraping does
  not breach terms governing "use" of the site. An account converts a weak
  browsewrap argument into an enforceable clickwrap one.
- Honest descriptive User-Agent with a contact address.
- 150–300 ms between requests; cache aggressively; poll daily, not hourly.
- Store facts (title, company, location, apply URL); link out for descriptions
  rather than republishing them. Facts are not copyrightable (*Feist*), but an
  individual job description is original prose and is.
- **Do not persist recruiter or referrer names or emails in the database.**
  DPDP Act 2023 s.3(c)(ii)(A) exempts only data the data principal *themselves*
  made public — a recruiter's details published by their employer are **not**
  exempt. Keeping them out of the database keeps them out of scope entirely.
  §3.7's CSVs are local, gitignored, and never transmitted.
- **Keep it off IBM hardware and IBM networks.**

**On "personal use".** It is not a legal defence and does not create a licence.
What it does is reduce practical risk to near zero on the three axes that drive
enforcement: no damages, no detection at low volume, and no target. Note that
**DPDP Act 2023 s.3(c)(i) exempts personal or domestic processing from the Act
entirely** — a genuine statutory exemption for a single-user tool, which would
vanish the moment anyone else used it. Since Phase 2 deploys this for one user,
the exemption survives; adding a second user changes the legal position and must
be treated as a new decision.

---

## 7. Testing

Extends the existing discipline rather than inventing a new one.

- **Recorded fixtures per new adapter.** The repo already does this for
  Greenhouse/Lever/Ashby/RSS; the new adapters follow the same shape. Fixtures
  must include the failure modes from §5 — an Ashby `200 []`, a Workday `422`,
  an Apple response with `format` omitted.
- **Table-driven eligibility tests** over real qualification blocks, including:
  Visa REF088653W's `"Bachelor's degree, OR 3+ years of relevant work
  experience"` (must resolve **eligible**), Amazon's `"1+ years of
  non-internship professional software development"`, a bare `"Senior Software
  Engineer"` title (must resolve **rejected** on proximity), and a block with no
  YOE signal at all (must reach Step 2, and on stub failure must land in
  `needs_eyeball`).
- **Step 3.5 tests must freeze the clock.** Candidate YOE is computed from
  today's date, so tests inject a fixed `today` and assert both counting bases
  independently — including one case where a requisition is eligible under
  `counts_from_graduation` and ineligible under employment-start, which is
  exactly the Amazon "1+ years" situation. A test that passes only because of the
  real current date is a test that breaks silently next month.
- **An FTC-detection test** on a real Amazon `SDE-1 (FTC)` title: eligible on
  every other check, rejected on `allow_ftc: false`, admitted on `true`.
- **Board identity verification test** — the `linkedin` → *"LI Test Company"*
  case becomes a regression fixture.
- **`ats_parse` guard tests** on hand-built PDFs via the existing
  `tests/pdfbuild.py`, including one with metadata keywords absent from body
  (expect WARN) and one with a broken text layer (expect FAIL).
- **Network stays blocked** by the existing autouse socket fixture. Opt out per
  test with `@pytest.mark.network`.
- Target: the 450 existing tests continue to pass, with new tests added per
  component. No existing test is modified to accommodate new code without that
  being called out.

---

## 8. Explicitly out of scope

Stated so these do not creep back in:

- **Any automated application submission.** Not on ATS boards, not on LinkedIn,
  not on Naukri. §1 covers why.
- **Cold-email or outreach message generation.** §3.7.
- **LinkedIn or Naukri data collection of any kind.** §3.1.
- **An "ATS match score."** No third party can compute one; every product
  selling one is selling a heuristic. The system reports **missing keywords as a
  list**, never a percentage.
- **PDF metadata keyword injection.** Removed, not retained.
- **A new side project.** Adding an eval harness, latency/cost numbers and
  failure modes to the *existing* internal MCP work converts a "no production
  LLM experience" rejection into the exact preferred-qualification language in
  the Visa and Sarvam JDs. That is worth more than any new repository.

---

## 9. Phase 2 sketch (not specified here)

The least-work path, because `jobfinder/web.py` **already** exposes
`/api/jobs`, `/api/applications`, `/api/keywords`, `/api/outcome`:

1. Containerise the Python engine; run the daily scan on a schedule.
2. Add single-user auth.
3. Build a Next.js + shadcn/ui front-end against the existing endpoints.

**No database migration and no rewrite of the guards or the LaTeX pipeline.**

Two constraints to design around: Vercel Hobby cron has a **one-per-day minimum
at ±59 min precision**, so use GitHub Actions cron (free, 5-minute granularity)
hitting a secret-protected route. And if PDFs are ever generated server-side,
use `@react-pdf/renderer` (0.3 MB — what Reactive-Resume moved to when it deleted
its Chromium dependency), not Puppeteer.

---

## 10. Success criteria

Phase 1 is done when:

1. `jf find` reaches all 41 verified boards plus the seeded Workday tenants,
   Oracle HCM hosts, Amazon/Apple/Atlassian/AMD, Careerjet and Unstop.
2. Every fetched requisition is classified into exactly one of `eligible`,
   `needs_eyeball`, `rejected(reason)` — with no silent drops.
3. No Senior/Staff/Principal requisition and no test-automation requisition
   appears in `eligible`.
4. Visa REF088653W (or an equivalent degree-substitution requisition) resolves
   **eligible**, proving the pattern that would otherwise be lost to a naive
   "3+ years" regex.
5. A Telegram digest arrives at 08:30 IST with eligible requisitions first and
   `needs_eyeball` second.
6. `jf pipeline --by-channel` reports application→response→interview per
   channel, with response latency bucketed into knockout / human-read / silence.
7. All four masters carry the T1 encoding fix; `/Keywords` holds no term absent
   from body text; the `ats_parse` guard passes on the selected master.
8. The full suite passes with no network access.

**What Phase 1 deliberately does not promise:** more applications per day. The
evidence says that number is not the constraint.
