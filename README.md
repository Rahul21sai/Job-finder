# Job Finder

Find jobs, then produce a tailored, ATS-optimised, metadata-injected resume PDF
in one command — without letting a language model invent things you'd have to
defend in an interview.

Replaces the `resume_studio.html` → copy `.tex` → Overleaf → compile → download
→ re-upload → inject → download loop with:

```bash
python jf.py apply 42
```

---

## Status

<!-- PLACEHOLDER: replace OWNER/REPO in the two badge URLs below with the real
     GitHub path (e.g. Rahul21sai/job-finder) once this repo has a remote. It
     has never been pushed, so until then the tests badge renders "repo not
     found" — that is a missing remote, not a failing build. -->
[![tests](https://github.com/OWNER/REPO/actions/workflows/tests.yml/badge.svg)](https://github.com/OWNER/REPO/actions/workflows/tests.yml)
[![python](https://img.shields.io/badge/python-3.13-blue)](https://www.python.org/downloads/)

**693 tests, all passing**, no network and no API spend.

CI runs the full suite on every push and pull request
([`.github/workflows/tests.yml`](.github/workflows/tests.yml)) with **no
secrets** — the suite needs none, because `tests/conftest.py` blocks the network
outright. `windows-latest` is the gating runner, since that is the platform the
project is developed on and the only one the suite is known to pass on;
`ubuntu-latest` runs alongside it as a non-blocking probe. Setup gotchas and the
two architectural rules a change must respect are in
[`CONTRIBUTING.md`](CONTRIBUTING.md).

| Area | State |
|---|---|
| LaTeX text/escape/section engine | **Verified** against the real master resume |
| Fabrication / structure / length / page / ats_text / **ats_parse** guards | **Verified**, mutation-tested |
| `\hypersetup` injection + `/Info` writing | **Verified** on real PDF bytes |
| Full pipeline, every guard, both retries | **Verified** against a stub provider |
| Every CLI command incl. exit codes and persistence | **Verified** through `jf.main()` |
| Every web route + "UI cannot drift from CLI" | **Verified** through `TestClient` |
| Discovery parsers (9 platforms) | **Verified** against recorded fixtures |
| **Eligibility gate** | **Verified**, incl. every LLM failure mode |
| Real LaTeX compile to PDF | **Verified** — MiKTeX pdflatex, 1-page, no ligatures |
| Live LLM call | **Blocked** — needs a key; see below |
| Adzuna / Careerjet | **Not run** — both need a free key |

### What it does that a job board does not

**It answers "can I actually get this one?" before you spend an evening on it.**

Requisition scarcity at an early-career level is the binding constraint, not the
size of the sweep. Measured 26-27 Sep 2026 from first-party job APIs: Visa India
had **1** engineering req at <=2 years of experience out of 45. Atlassian India
had **0**. Salesforce India **0**. JPMorgan **0** at SE-I. Amazon, 7 of its 100
most recent.

So every fetched posting goes through a gate, and lands in exactly one bucket:

```
eligible        cleared YOE, title proximity, location and contract type
needs_eyeball   something could not be read - never guessed either way
rejected        with the specific failing check recorded
```

Ordered so cost follows confidence. Title proximity and location are free and
reject ~99% of a raw sweep; an HTTP round trip for the job description and a
token spend on classification are only ever paid for a candidate that already
cleared them. On a 7,379-job database that is 83 candidates, not 7,379.

The gate encodes two measured effects. **Title proximity**: a 200-application
study found a 22% screen rate when the most recent title is within one level of
the JD's, and **4% at 2+ levels off**. **Channel**: across 38M applications, a
warm referral converts at **6.4%** application-to-offer against **0.18%** for
cold apply - so `jf pipeline --by-channel` measures channel in your own data, and
response latency tells you *what* rejected you (minutes = an ATS form-answer
knockout, days = a human read it, silence = queue filtering).

Full evidence, with sources, in `docs/research/`.

### What it deliberately does not do

**It never submits an application.** Not a safety default - a conclusion from the
evidence. One user ran seven paid auto-apply tools for a month each and published
every number: **~700 applications, 3 interviews, 0 offers**. Another spent $639
over 78 days for 1,283 applications and 6-7 interviews. LazyApply's own 30-day
test managed **0 successful submissions on Workday and 0 on Taleo** across 892
attempts - which is most of the enterprise market. Indeed shipped auto-submit in
July 2026, killed it four weeks later, and banned third-party automation in its
ToS. Both of the most-starred open-source job agents refuse to auto-submit too.

**It does not write PDF metadata keywords that are absent from the body text.**
They do nothing. Apache Tika's PDFParser routes DocInfo/XMP into a `Metadata` map
and body text into the `ContentHandler` - structurally disjoint channels -
verified locally by writing sentinels to `/Keywords` and finding them in the file
bytes but absent from both pypdf and poppler extraction.

**It does not touch LinkedIn, Naukri, Instahyre or Uber.** Reasons are recorded
per source in `REFUSED_SOURCES` in `jobfinder/discover/__init__.py`.

**It does not generate outreach messages.** Referral ranking outputs named humans
tied to a live requisition and stops. The scarce input is a credible reason to
reply, which is content, not tooling.

### The ICA key has expired

The gateway distinguishes three credential states, and the stored key hits the
third:

| Key | Gateway response |
|---|---|
| Empty / malformed | `400 {"error":"Invalid icaKey"}` |
| Unrecognised | `401 {"error":"Unknown icaKey"}` |
| **Real but stale** | **`401 {"error":"Developer API key has expired"}`** |

That last message means the wiring is intact and the credential simply aged out.
Regenerate it in the **ICA UI → Settings → API Keys → ICA APIs**, put it in
`.env`, and confirm with:

```bash
python jf.py doctor --ping
```

`--ping` exists because `doctor` alone cannot tell a valid key from an expired
one — it only sees that a key is *present*. One ~16-token call settles it.

---

## One-time setup

```bash
powershell -ExecutionPolicy Bypass -File setup.ps1
```

That creates the venv, installs dependencies, copies `.env.example`, finds the
LaTeX engine and runs the test suite. The three things worth knowing:

**Use a virtualenv.** Not a style preference: Windows long-path support is
disabled here and the Microsoft Store Python has a 153-character
`site-packages` path, so `pip install anthropic` fails with
`ModuleNotFoundError: No module named 'anthropic.types.shared'`. A project venv
shortens that to 74 characters and it installs cleanly. Use
`.venv/Scripts/python.exe` for every command.

**API key.** `cp .env.example .env`, then set `ANTHROPIC_API_KEY`,
`GROQ_API_KEY` (free tier, good for batch) or `ICA_API_KEY`.

**LaTeX engine.** MiKTeX per-user, no admin:

```bash
winget install --id MiKTeX.MiKTeX --source winget --scope user
initexmf --force --mklinks
initexmf --set-config-value="[MPM]AutoInstall=1"
```

`--mklinks` matters: a fresh MiKTeX ships `miktex-pdflatex.exe` but no plain
`pdflatex.exe`, so engine discovery would miss it. Discovery also searches
`PDFLATEX_SEARCH_DIRS`, because a per-user install does not join the PATH of an
already-running shell. Alternatively `jf doctor --install-engine` fetches
tectonic (21MB, checksum-pinned), or `--skip-compile` hands you the `.tex` for
Overleaf.

### Why pdflatex beats tectonic here

Tectonic is XeTeX-based and emits **ligature glyphs**: `fi` becomes U+FB01, `fl`
becomes U+FB02. Text extracted from its PDF reads `Certiﬁed`, `workﬂows`,
`classiﬁes`. An ATS matching exact text misses every one.

Every resume previously submitted via Overleaf — which uses pdflatex — contains
**no ligature glyphs at all**, verified against three real submitted PDFs. So
`ENGINE_ORDER` puts `pdflatex` first, the `ats_text` guard warns when ligatures
appear, and the coverage scorer normalises via NFKC so the *score* is right
either way.

Two fixes that do **not** work under tectonic, both tested rather than assumed:
`\input{glyphtounicode}` + `\pdfgentounicode=1` (pdfTeX primitives), and
microtype's `\DisableLigatures` (errors with *"Disabling ligatures of a font is
only possible"*).

---

## Usage

```bash
# From a JD file
python jf.py tailor --jd jds/amazon_sde.txt \
  --company Amazon --role "Software Development Engineer"

# Pick a different master
python jf.py tailor --resume master/Rahul_Vudumula_Amazon_SDE_Resume.tex \
  --jd jds/x.txt --company Amazon --role SDE

# Discover, then apply
python jf.py find --limit 30
python jf.py apply 42 --mark-applied

# Many at once
python jf.py batch --jobs jobs.json
python jf.py batch --top 10 --min-score 70

# What you actually qualify for
python jf.py eligible
python jf.py eligible --bucket needs_eyeball
python jf.py digest                 # the daily brief
python jf.py digest --send          # ... to Telegram

# Named humans tied to one requisition (you write the messages)
python jf.py referrals 42

# Track outcomes and see what the market asks for
python jf.py pipeline
python jf.py pipeline --keywords
python jf.py pipeline --by-channel  # conversion + rejection mechanism
python jf.py pipeline --set-outcome 7 interview
python jf.py respond 7 knockout     # minutes = a form answer, not the resume

# Local web UI
python jf.py serve            # http://127.0.0.1:8765

# Environment and gateway checks
python jf.py doctor --ping
python jf.py ica-models --grep claude
python jf.py boards
```

### Masters available

| File | For |
|---|---|
| `Rahul_Vudumula_Resume.tex` | The base master everything else derives from |
| `Rahul_Vudumula_AI_Engineer_Resume.tex` | AI/ML roles — LLM/RAG/agents framing |
| `Rahul_Vudumula_Amazon_SDE_Resume.tex` | Amazon SDE — Leadership Principles, quantified |

---

## How it works

### Two API calls, never one

LaTeX contains `{`, `}`, `\` and `$`, which break JSON string encoding. Asking
for tailored LaTeX *inside* JSON fails essentially every time — that was the
`Could not parse model response` error in earlier versions of Resume Studio.

```
Call 1   JD only          → {"keywords": [...], "subject": "...", "changes_summary": "..."}
Call 2   JD + master.tex  → raw .tex, no JSON wrapper at all
```

Call 1's keywords feed Call 2 *and* the PDF metadata *and* the fabrication
guard, so the calls are ordered, not independent.

### Metadata goes in twice, on purpose

The master `.tex` hardcodes `pdftitle`/`pdfauthor` inside `\hypersetup`.
`hyperref` writes `/Info` and, depending on the build, an XMP packet.
`pypdf.add_metadata()` rewrites **`/Info` only** — so a post-hoc-only approach
can leave `/Info` saying "Amazon" while XMP still carries the generic title.

So the `\hypersetup` block is rewritten **before** compiling, and `pypdf` runs
**after** to add `/Creator`, `/Producer`, `/ModDate`. Keywords are LaTeX-escaped
going in: `R&D` and `100%` would otherwise fail the compile.

### Six guards

`"never fabricate"` in a prompt is an instruction with no enforcement. These are
the enforcement, and they run **before** the compile — a fabricated claim in a
cleanly-compiling PDF is worse than no PDF.

| Guard | Blocking | Catches |
|---|---|---|
| **fabrication** | yes | Numbers or technologies absent from the master: `Kubernetes`, `scikit-learn`, `CI/CD`, `7 years`, `45%` |
| **structure** | yes | Deleted `\end{itemize}`, removed skills table, dropped section, edited preamble |
| **length** | no | A section grew past budget and may spill to page two |
| **page_count** | no | It actually did — and the pipeline then re-tailors shorter, once |
| **ats_text** | no | Ligature glyphs that break exact-match keyword parsing |

**How the fabrication guard avoids crying wolf.** Terms fall into three tiers:

1. **Technology-shaped** — `TensorFlow`, `C++`, `Node.js`, `CI/CD`, `AWS`.
   Always a claim.
2. **Known technology names** — `Kubernetes`, `Terraform`, `Django`. Shaped like
   prose, so a curated list catches them regardless of the JD.
3. **Everything else** — only a claim if the JD asked for it. A single
   capitalised word is shaped identically to the first word of a sentence, so
   `Kubernetes` and `Systematically` cannot be told apart by form alone.

Plus an inflection-aware word check, so the list holds one form per word instead
of six. Real misses this fixed on live runs: `systematically`, `code-review`,
`prototype-to-production`, `Java-based`, `LLM/ML`.

`--allow-new-claims` downgrades fabrication from blocking to reporting. It does
not silence it: flagged claims still print and are still recorded. For a claim
that is true but simply absent from the one-page resume, prefer
`keyword_allowlist` in `jobfinder.yml` — a reviewable decision rather than a
blanket override.

### Nothing is ever lost

The tailoring is the expensive artifact, not the PDF. The `.tex` is written
immediately after Call 2 and survives every downstream failure — blocking guard,
missing engine, LaTeX error. On a compile failure you also get
`<name>_FAILED.tex` and the last 50 log lines.

### Two retries you would otherwise hit by hand

- **Truncation.** A live call with ~3,300 input tokens and `max_tokens=8192` came
  back cut off mid-word after ~900. Unhandled, that surfaced as *ten* cascading
  structure failures with one root cause. Now detected and retried with a
  doubled budget; a refusal does not burn retries.
- **Page overflow.** If the compiled PDF gains a page, the pipeline re-tailors
  once with an explicit instruction to cut, re-runs the guards, and keeps the
  shorter version only if it actually fits.

### Why the two halves are one app

1. A discovered job's description **is** the JD. No copy-paste step exists.
2. Call 1's keywords are stored per application, so `jf pipeline --keywords`
   shows what the target market asks for and which of those are on your CV.
3. The `applications` table records what was sent where at what coverage, with
   the outcome — so `jf pipeline` can eventually answer whether higher coverage
   correlates with more callbacks.

---

## Configuration

`profile.yml` from the `career-ops` clone next door
(`../job hunter/config/profile.yml`) is read automatically for your name and
target roles. Skills come from the **master `.tex`**, because that is the
document actually being submitted and the only source that cannot disagree with
it. Its `cv.md` is deliberately ignored for the same reason.

Override anything: `cp jobfinder.example.yml jobfinder.yml`.

### Job sources

Nine platforms. Every one is either documented by its vendor as public, or
explicitly permitted in that host's `robots.txt`:

| Source | Reaches |
|---|---|
| Greenhouse / Lever / Ashby | startups and scaleups. 28 curated tokens **plus 93 verified boards** resolved from the target-company lists, giving 41 boards with live India roles |
| **Workday** (POST `/wday/cxs/...`) | Visa, Salesforce, Target, Shell, Philips |
| **Oracle HCM** (`recruitingCEJobRequisitions`) | **JPMorgan (1,666 reqs)**, American Express |
| **Internal boards** | Amazon, Apple, Atlassian, AMD |
| **Careerjet v4** | the widest free India net — 5,721 SDE Bengaluru hits |
| **Unstop** | India-native, early-career heavy |

Greenhouse is fetched **without** `?content=true`: across ~20 boards that meant
7,000 descriptions, a three-minute fetch and a 48MB database, to rank a list that
only needs title and location. The gate then fetches the description for the
handful of candidates that clear title proximity and location, and `jf apply`
re-fetches the full JD for the one job you are applying to.

**Workday is only tractable because of one trick.** Tenant, shard and site slug
are each independently unguessable, but
`{tenant}.{shard}.myworkdayjobs.com/robots.txt` lists every site slug on its
`Sitemap:` lines. HTTP 200 is a hit and **422 is a miss** — not 404.

**Never validate an ATS response on HTTP status alone.** SmartRecruiters and
Breezy answer `200` with an empty result set for *any* slug including nonsense,
so they are reachable by explicit slug but never by discovery. Ashby answers
`200 []` both for an unknown token and when rate-limiting. Apple silently returns
zero results if the `format` key is missing from the POST body.

**Goldman Sachs is reached too**, via its own Oracle tenant. `higher.gs.com` is
a branded front end whose `robots.txt` allows exactly one prefix, `/roles/` — and
that page server-renders the Oracle apply URL, which names the tenant. The
permitted page volunteered the endpoint; see `jobfinder/discover/goldman.py`.

**LinkedIn, Naukri, Instahyre and Uber are refused**, each with its reason
recorded in `REFUSED_SOURCES` in `jobfinder/discover/__init__.py` so a gap never
reads as an oversight. LinkedIn is also the account the search itself depends on.

Applications are never submitted automatically — see "What it deliberately does
not do" above for the evidence, not just the policy.

---

## Testing

```bash
.venv/Scripts/python.exe -m pytest tests/ -q
```

693 tests, ~35 seconds, no network and no API spend.

| File | Covers |
|---|---|
| `test_latex.py` | escaping, comments, `tex_to_text`, sections, balance, deterministic repairs |
| `test_guards.py` | all five guards, both directions, plus the three-tier term classification |
| `test_pdfmeta.py` | filename sanitisation, `\hypersetup` rewrite, idempotence |
| `test_pdf_roundtrip.py` | `/Info` round-trip, page counting, ligature normalisation, coverage |
| `test_llm.py` | `extract_json`, fence stripping, provider resolution, auth-error detection |
| `test_ica.py` | namespace/URL construction, all 15 response shapes, expired-key handling |
| `test_scoring.py` | fit scoring, especially the remote-region location rules |
| `test_store.py` | dedup fingerprinting, display-field refresh, market signal |
| `test_discover.py` | board and RSS parsers, HTML extraction, dedupe, no-collision check |
| `test_compiler.py` | engine discovery, argv construction, log decoding, consent |
| `test_pipeline_stub.py` | full `tailor.run()` — call order, injection order, both retries |
| `test_cli.py` | every subcommand through `jf.main()` — exit codes, persistence |
| `test_web.py` | every route, plus an assertion that the UI cannot reimplement logic |
| `test_eligibility.py` | the gate: YOE extraction, title levels, both counting bases, and every LLM failure mode |
| `test_discover_workday.py` / `test_discover_oracle.py` | Workday CXS and Oracle HCM, incl. 422-is-a-miss and the pagination hard stop |
| `test_discover_internal.py` | Amazon, Apple, Atlassian, AMD — incl. Apple's mandatory `format` key |
| `test_discover_aggregators.py` | Careerjet Basic auth and Unstop's double-nested payload |
| `test_board_registry.py` | the 93 verified boards, and refusal of the one rejected false positive |
| `test_ats_parse.py` | the sixth guard, incl. a broken text layer that the ligature check passes |
| `test_notify.py` | the digest, its hard 4096-char cap, and that a quiet day reads as normal |
| `test_referrals.py` | ranking, and that the module can never reach the database |

Two testing decisions worth knowing:

- **Network access is blocked**, not merely avoided. An autouse fixture patches
  `socket` so any accidental real request fails immediately; loopback is allowed
  because asyncio's self-pipe and `TestClient` need it. This exists because a
  mispatched board adapter once made a live request to `boards-api.greenhouse.io`
  and took 60 seconds to fail — and it has since caught a web test about to hit a
  real HTTPS endpoint. Opt out with `@pytest.mark.network`.
- **PDFs are hand-built** in `tests/pdfbuild.py` — a minimal valid PDF whose text
  pypdf can extract — so the metadata, page-count and coverage code is tested on
  real PDF bytes without needing LaTeX.

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'anthropic.types.shared'`**
Windows long paths. Use the venv — see setup.

**`Developer API key has expired`**
Regenerate in the ICA UI (Settings → API Keys → ICA APIs), update `.env`, verify
with `jf doctor --ping`.

**`No LaTeX engine available`**
`jf doctor --install-engine`, or add `--skip-compile` and use Overleaf.

**`pdflatex produced no PDF`**
Read `output/<name>.log` and paste `output/<name>_FAILED.tex` into Overleaf. The
usual cause is an unescaped character in a JD-derived keyword; if so that is a
bug in `latex_escape` and there should be a failing test for it.

**Blocked by the fabrication guard**
Read the flagged items. If one is genuinely invented, the guard is doing its job
— re-run for a different tailoring. If it is true but missing from the resume,
add it to `keyword_allowlist` in `jobfinder.yml`.

**Tailored resume is two pages**
The pipeline already re-tailors once, shorter. If it still overflows, both
`length` and `page_count` warn and you can trim by hand.

**`jf find` returns nothing**
Adzuna needs a key; board tokens may have changed. `jf boards` re-probes them.
