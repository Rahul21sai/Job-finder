# Research — Sep 2026

Six agents, ~1.5M tokens, every substantive claim verified against a live
endpoint, a primary source, or a local experiment. This drove the Req Radar
design; the spec and plan argue from it.

## What is in this folder

Eight full briefs, copied out of ephemeral session storage:

| File | Covers |
|---|---|
| `ai-job-search-auto-apply-landscape-research-brief.md` | The whole commercial landscape, incl. India-native tools and the open-source floor |
| `automated-job-application-submission-in-2026-feasibility-effecti.md` | Whether auto-apply is technically possible, effective, or safe |
| `how-a-1-yoe-bengaluru-developer-actually-lands-a-product-company.md` | Channel conversion, timelines per company, the 2-month plan |
| `part-c-the-1-year-experience-qa-flavored-title-problem-bengaluru.md` | The QA→SDE positioning problem specifically |
| `batch-a`, `batch-b`, `batch-c`, `long-tail` | Sub-agent deep dives on competitor clusters and the resume/ATS/interview cluster |

**Three reports were delivered inline and never persisted**: ATS parsing
reality, job-data acquisition, and open-source building blocks. Their
load-bearing findings are written out below — this is a digest from notes, not
the original text, so treat the quotes as accurate and the coverage as partial.

---

## The finding that reordered the project

**Requisition scarcity at Rahul's level is the binding constraint** — not
tailoring quality, not application throughput, not channel. First-party job-API
pulls, 26–27 Sep 2026:

| Company (India) | Open eng reqs | Reqs at ≤1–2 YOE |
|---|---|---|
| Amazon India | 238 | 7 of the 100 most recent (69 of 100 want 3+ years) |
| Visa India | 45 | **1** |
| Atlassian India | 28 | **0** — lowest open IC rung is Backend SWE II |
| Salesforce India | sample all senior | **0** — Futureforce is US-only |
| JPMorgan India | ladder starts at SE-**II** | **0** at SE-I |

A perfect application machine aimed at zero eligible requisitions produces zero
offers.

---

## Digest: ATS parsing reality (not persisted)

**PDF metadata keywords are inert. This was the single most consequential
finding, because the existing tool was built around them.**

Four independent lines of evidence, no credible counter-evidence:

1. **Parser architecture.** Apache Tika's `PDFParser.parse()` takes both a
   `ContentHandler` and a `Metadata` map. `extractMetadata()` writes DocInfo
   into `Metadata`; body text goes to the handler via `PDF2XHTML`. The standard
   `BodyContentHandler` receives *only* content-stream text. Structurally
   disjoint channels.
2. **Vendor pipeline.** Textkernel/Sovren document a text-first pipeline and
   expose no DocInfo-derived field across 50+ documented candidate fields.
3. **Local experiment.** Sentinel strings written to `/Keywords`, `/Subject` and
   `/Title` are present in the file bytes (`grep` on the raw file) and absent
   from both `pypdf.extract_text()` and poppler `pdftotext`.
4. **A vendor against its own interest.** Rezi — who would profit if it worked —
   states plainly that PDF metadata does not affect ATS.

Confirmed on the real artifact: `Naga_Sai_Rahul_Vudumula_Amazon_SDE_Resume.pdf`
carried **44 keywords, 10 of which appear nowhere in the body text**, including
four Amazon Leadership Principles. Inert, and a keyword-stuffing signature in a
field a recruiter may read.

**What actually moves the needle**, strongest evidence first:

1. **Knockout questions** — the only near-universal automated gate. One VP of HR
   reports the visa-sponsorship question alone removes ~30% of applicants to
   technical roles. Nothing done to a PDF survives a `No`.
2. **Writing quality.** The strongest causal evidence in the entire literature:
   a randomised field experiment over **480,948 jobseekers** found algorithmic
   writing assistance produced an **8% increase in hire probability** (95% CI
   3–13%), 7.8% more offers, 8.4% higher wages, no drop in employer
   satisfaction. arXiv 2301.08083, published in Management Science.
3. **Making the file parse.** A misparsed resume is not rejected, it is
   misfiled, and stops appearing in recruiter searches.
4. **Filling every optional form field** even after uploading a resume.

**Debunked:** the "75% of resumes are rejected by ATS before a human sees them"
statistic traces to a **2012 Preptel sales pitch**; Preptel folded Aug 2013 and
never published a methodology. Zero Google Scholar support.

**Contested, and left contested:** per-JD tailoring. Huntr reports 4.23% vs
2.07% interview rate over 1.6M applications — but Huntr sells tailoring, the data
is observational, and its own numbers show interview rate falling from 9.25% at
11–20 applications to 2.58% at 100+, so "tailorers" and "low-volume well-targeted
applicants" are the same population. A controlled study (Wingate et al., n=183)
found tailoring **non-significant** for interviews (p=0.339) once writing quality
was controlled. Reconciliation: the evidence supports *relevance and vocabulary
alignment*, which tailoring is one way to achieve — not rewriting a whole resume
per application.

**LaTeX-specific:** OT1 encoding renders `fi`/`fl` as U+FB01/U+FB02 on
extraction. Fix is `\usepackage[T1]{fontenc}` + `lmodern` + `glyphtounicode` +
`\pdfgentounicode=1`. Do **not** also load `cmap` — it writes the same PDF
structures and reader behaviour becomes undefined.

**The robust test is a known-literal round-trip, not a ligature check.** A broken
text layer can drop or substitute characters without ever emitting a U+FB0x
glyph. Proven here: `RESUME_Rahul_Metadata_Enhanced.pdf` passes
`check_ats_text_fidelity` while `AEM`, `Bengaluru`, `B.Tech` and `LangChain` are
all absent from its extracted text.

---

## Digest: job data acquisition (not persisted)

**The ATS public job-board APIs are the goldmine, and they are not a grey area.**
Two vendors say so in writing:

- Greenhouse docs: *"Job Board data is publicly available, so authentication is
  not required for any GET endpoints."*
- Lever's own `postings-api` repo: *"These jobs may be scraped by third
  parties."*

Verified live from this machine (see `tools/probe_ats.py` and
`data/targets/ats_map.json`):

| Platform | Shape | Auth |
|---|---|---|
| Greenhouse | `GET boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true` | none |
| Lever | `GET api.lever.co/v0/postings/{slug}?mode=json` | none |
| Ashby | `GET api.ashbyhq.com/posting-api/job-board/{slug}` | none |
| Workday | **POST** `{tenant}.{shard}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs` | none |
| Oracle HCM | `GET {host}/hcmRestApi/.../recruitingCEJobRequisitions?finder=findReqs;siteNumber=CX_####` | none |
| Careerjet v4 | `GET search.api.careerjet.net/v4/query` | Basic, key as username, empty password |
| Unstop | `GET unstop.com/api/public/opportunity/search-result` | none |

**Company→ATS for the named targets:** JPMorgan → Oracle HCM (`jpmc`, CX_1001,
1,666 reqs) · Visa → Workday (`visa.wd5/Visa`) · Salesforce → Workday
(`wd12/External_Career_Site`, 1,522) · Target → Workday (`wd5/targetcareers`) ·
Shell → Workday (`wd3/ShellCareers`) · Philips → Workday
(`wd3/jobs-and-careers`) · Amex → Oracle HCM (`egug.fa.us2`, CX_1) · Apple,
Amazon, Atlassian, AMD → internal/Phenom. **Goldman Sachs: no fetchable endpoint
found** — `higher.gs.com` is Next.js + Apollo GraphQL and every candidate path
404s. Real gap.

**The technique that makes Workday tractable:** `GET
{tenant}.{shard}.myworkdayjobs.com/robots.txt` lists every site slug on its
`Sitemap:` lines. Tenant, shard and site are each independently unguessable
otherwise. HTTP **200 = hit, 422 = miss** (not 404).

**Traps that silently shrink coverage:**

- **SmartRecruiters and Breezy return `200` with an empty result for ANY slug**,
  including nonsense — so probing them manufactures false positives. Validate on
  job count, never HTTP status.
- **Ashby returns `200 []` for both an unknown token and rate-limiting.**
- **Apple returns 0 results with HTTP 200 if the `format` key is omitted** from
  the POST body.
- **India location strings are not substring-matchable.** Stripe's board alone
  spells Bangalore seven ways; 274 distinct location strings overall. A
  Salesforce query for "Software Engineer India" returns **"Indiana –
  Indianapolis"**.

**Zero-India sources, measured — not worth integrating:** RemoteOK 1 of 99 ·
Remotive 18 jobs total with filters ignored · Himalayas 0 of 20 · Arbeitnow 0 of
286 · Jobicy absent from all 55 geo slugs · Jobspresso feed dead since Oct 2020 ·
Stack Overflow Jobs shut down 2024 · Indeed Publisher API DNS-dead.

**Legal.** The exposure is **contractual, not criminal**. *Van Buren v. United
States*, 593 U.S. 374 (2021): using authorised access for an improper purpose is
not a CFAA violation. *hiQ v. LinkedIn*, 31 F.4th 1180 (9th Cir. 2022): scraping
public data does not violate the CFAA — but hiQ **lost** on breach of LinkedIn's
User Agreement in Nov 2022. *Meta v. Bright Data* (N.D. Cal. Jan 2024): Bright
Data won because its scraping was logged-off, so Meta's terms governing "use" did
not attach. **Operative rule: do not create an account on a site you collect
from.**

**India:** DPDP Act 2023 **s.3(c)(i)** exempts personal or domestic processing
from the Act entirely — a real statutory exemption for a single-user tool that
vanishes the moment anyone else uses it. **s.3(c)(ii)(A)** exempts only data the
data principal *themselves* made public, so a recruiter's details published by
their employer are **not** exempt — which is why this tool never persists
recruiter names or emails. No Indian judgment on scraping public pages appears to
exist; treat the *hiQ* analogy as untested here.

**Refused:** LinkedIn (UA §8.2, and it is the account the search depends on) ·
Naukri (`robots.txt` sets `Disallow: /` specifically for `claudebot`,
`Claude-User`, `Claude-SearchBot`; also a one-time-use `nkparam` token) ·
Instahyre (ToS forbids it verbatim despite permissive robots.txt — robots.txt is
not permission) · Uber (CSRF gate is a real access control).

---

## Digest: open-source building blocks (not persisted)

Star counts and commit dates from live `api.github.com` calls, 26–27 Sep 2026.

**Use:** Reactive-Resume (43,443★, MIT, committed same-day — and it *deleted* its
Chromium dependency in v5.1.0 in favour of client-side `@react-pdf/renderer`,
which is the strongest available signal on the PDF-on-serverless question) ·
shadcn/ui (124,624★) · Vercel AI SDK · WXT for extensions (Plasmo's `pushed_at`
says 2026-09-26 but its default branch has not moved in **16 months** — a classic
looks-maintained-isn't trap).

**Read, don't depend:** JobSpy (4,354★ but **7 months stale**, PyPI release 14
months old, no Naukri support) · JobFunnel (**archived**) · `job-radar`'s README,
which is the best free documentation of ATS endpoint traps.

**Avoid:** OpenResume (**AGPL-3.0** — deploying a hosted app obliges you to
publish your source — and 23 months stale) · Skyvern (AGPL) · `pyresparser`
(GPL + abandoned since 2019).

**Flagged as star-count laundering:** the 31,672★ **AIHawk** job applier no
longer exists as a job tool. Both old paths 301-redirect to
`feder-cr/invisible_playwright_mcp`, a stealth anti-bot Playwright server, with
the README scrubbed of any mention of job applications while retaining the
original stars and forks. It also relicensed, so **every existing AIHawk fork is
AGPL**. The one idea worth keeping from it is purely negative: it got users'
LinkedIn accounts restricted.

**Vercel limits that actually bite** (docs updated 2026-08-24): bundle 250 MB
standard · Hobby max duration **300s** (not the old 10s) · **response body 4.5
MB** · **Vercel Cron on Hobby has a one-per-day minimum at ±59 min precision**,
so use GitHub Actions cron instead.

---

## Digest: auto-apply — the verdict

**Mass auto-apply is a trap.** It optimises the one step that was never the
bottleneck, and the outcome evidence is consistently bad.

| Source | Volume | Result |
|---|---|---|
| One user, 7 paid tools, one month each, published every number | **~700 applications** | **3 interviews, 0 offers** — then got hired through a cousin's referral |
| Another, $639 over 78 days | **1,283 applications** | 6–7 interviews (**<1%**); *"95% of the jobs these tools apply for are complete garbage"* |
| LazyApply, 30-day hands-on, Premium | **892 applications** | 13 callbacks, 4 interviews; **0 submissions on Workday, 0 on Taleo** |
| Massive's own FAQ | 100 | *"Most people get 1-2 interviews every 100 applications"* |

Against that, vendors claim 94%, 95% and "61% within 10 days" — all published
without methodology, one to two orders of magnitude above every measured number
including vendors' own.

**The platforms closed the door in 2026.** Indeed shipped "Apply For Me" on
7 Jul 2026, **paused the automatic mode on 4 Aug** after employer pushback over
being billed for bot-generated submissions, and **banned third-party automation
in its ToS on 17 Jul 2026** — which applies in India. LinkedIn never offered it
and prohibits it. Naukri engineers against it. OpenAI's ChatGPT agent, which
everyone assumed would eat this category, is **discontinued**.

**Workday is the universal wall** — documented failure for every product that
claims submission. The blocker is not CAPTCHA, it is **account-per-tenant**:
every employer is a separate tenant with its own candidate account and email
verification, and nothing carries over.

**Both of the most-starred open-source job agents (15.7k★ and 9.1k★) deliberately
refuse to auto-submit.** career-ops states the principle: *"automate analysis,
not decisions."*

**And the numbers that redirect the effort.** From a 200-application experiment
that cross-tabbed its variables:

| Lever | Effect |
|---|---|
| Tailoring | screen rate 9% → **14%** (real, modest) |
| **Channel** | careers page 14% · LinkedIn Easy Apply **7% with 0 screens from 41** · cold email to hiring manager 60% · **warm referral 86%** |
| **Title proximity** | **22%** screen rate within one level of the JD — **4%** at 2+ levels off |

Ashby, 38M+ applications: warm referral **6.4%** application→offer, being sourced
**1.5%**, cold apply **0.18%**. Referrals are ~1% of applications and ~17% of
hires.

**So the honest statement is not "tailor more."** Tailoring is table stakes
within a channel that barely works; the leverage is in changing channel, and in
only applying where your current title is within one level of the target. Both
are now enforced in code — the eligibility gate hard-filters on title proximity,
and `pipeline --by-channel` measures channel in his own data.

**The two genuinely unsolved, ToS-safe features nobody ships:** *is this posting
real* (Greenhouse's own platform data: **18–22% ghost jobs every quarter**; a
ResumeBuilder survey of 1,641 hiring managers: **40% of companies posted a fake
listing in the past year**) and *did my application actually arrive*.

---

## Timeline reality

**IBM India enforces a 90-day notice period** for joiners on/after 18 Jul 2022,
irrespective of probation. Buyout is at the employer's option and routinely
refused. **So "joined by 30 Nov" is impossible at every company on the list; the
only coherent goal is a signed offer letter by 30 Nov with a Feb–Mar 2027 start.**

**Reachable in 9 weeks:** Indian product startups/fintech (2–3 wks; Glassdoor
days-to-hire: Zerodha 9, Groww 12, Zepto 12, PhonePe 13) · Rippling (~3.5 wks
once in the funnel) · AMD (2–4 wks) · Microsoft (if shortlisted by mid-Oct) ·
Amazon (coin-flip) · JPMorgan (the one viable bank).

**Not reachable:** Google (3–12 months, team match) · Apple (up to 7 months) ·
Goldman Sachs (offer approval *alone* 50 days–4 months) · Visa (3–5 months) ·
Atlassian · Salesforce · Uber (10% global layoff Sep 2026).

Apply to the slow ones anyway — one application each, as Q1–Q2 2027 pipeline. The
mistake is counting them toward November.

---

## Method note

Vendor marketing, competitor-published content and independent evidence are
labelled separately throughout the full briefs. That mattered: nearly every
"independent review" in this category is SEO content published by a direct
competitor, and at least one vendor publishes a fabricated per-ATS
"match-score delta" table whose numbers nobody outside those ATSs could obtain.

The `exa` MCP server is on a shared free tier and hit its rate limit partway
through, which degraded coverage; gaps are listed in each brief. `WebSearch` is
unavailable on this gateway by design.
