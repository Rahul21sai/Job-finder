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

**450 tests, all passing**, no network and no API spend.

| Area | State |
|---|---|
| LaTeX text/escape/section engine | **Verified** against the real master resume (pinned at 3,107 rendered chars) |
| Fabrication / structure / length / page / ats_text guards | **Verified**, mutation-tested (neutering fabrication fails 25 tests) |
| `\hypersetup` injection + `/Info` writing | **Verified** on real PDF bytes |
| Full pipeline, every guard, both retries | **Verified** against a stub provider |
| Every CLI command incl. exit codes and persistence | **Verified** through `jf.main()` |
| Every web route + "UI cannot drift from CLI" | **Verified** through `TestClient` |
| Discovery parsers (Greenhouse/Lever/Ashby/RSS) | **Verified** against recorded fixtures |
| Real LaTeX compile to PDF | **Verified** — MiKTeX pdflatex, 1-page, no ligatures |
| Live LLM call | **Blocked** — the ICA key has expired; see below |
| Adzuna | **Not run** — needs a free `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` |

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

# Track outcomes and see what the market asks for
python jf.py pipeline
python jf.py pipeline --keywords
python jf.py pipeline --set-outcome 7 interview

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

### Five guards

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

28 board tokens ship configured and probed (`jf boards` re-checks them).
Greenhouse is fetched **without** `?content=true`: across ~20 boards that meant
7,000 descriptions, a three-minute fetch and a 48MB database, to rank a list that
only needs title and location. `jf apply` re-fetches the full JD for the one job
you are applying to.

**Coverage caveat.** Public ATS boards reach startups and mid-size product
companies. They do **not** reach JPMorgan, Goldman Sachs, Visa or Apple, which
run Workday or Taleo with no public API. For those, `jf tailor --jd <file>`.

**LinkedIn and Naukri are not scraped.** Their terms prohibit automated access,
detection is active, and the penalty is restriction or permanent ban of the
account you are job-hunting with. `jobfinder/discover/__init__.py` documents the
adapter slot so the choice stays explicit.

Applications are never submitted automatically. Many ATS prohibit it, and mass
low-quality submissions risk blacklisting at your actual target companies.

---

## Testing

```bash
.venv/Scripts/python.exe -m pytest tests/ -q
```

450 tests, ~18 seconds, no network and no API spend.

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
