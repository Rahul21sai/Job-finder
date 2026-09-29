# Contributing

A single-author personal tool. No CLA, no PR template, no review rota — this
file exists to record the three things that are genuinely easy to get wrong.

## Setup

```bash
powershell -ExecutionPolicy Bypass -File setup.ps1
```

**Use the venv for every command.** Not a style preference. Windows long-path
support is disabled on the dev machine, and the Microsoft Store Python has a
153-character `site-packages` path, so a system-Python `pip install anthropic`
fails with a confusing:

```
ModuleNotFoundError: No module named 'anthropic.types.shared'
```

The package appears to install fine; only a nested import fails, which sends you
looking for a broken release instead of a path limit. A project venv shortens the
path to 74 characters and it installs cleanly. So:

```bash
.venv/Scripts/python.exe jf.py doctor
.venv/Scripts/python.exe -m pytest tests/ -q
```

Dependencies live in `requirements.txt` and that is the only place they belong.
`pyproject.toml` is tool configuration only — it deliberately has no `[project]`
or `[build-system]` table, because `jf.py` runs directly as a script and
`setup.ps1` installs from `requirements.txt`.

## Tests

```bash
.venv/Scripts/python.exe -m pytest tests/ -q
```

Fast, and it needs no API key and no network. **Network access is blocked, not
merely avoided**: an autouse fixture in `tests/conftest.py` patches `socket`, so
a test that tries to reach the internet fails immediately instead of hanging for
60 seconds. Loopback is allowed because asyncio's self-pipe and FastAPI's
`TestClient` need it. If a test genuinely must go out, mark it
`@pytest.mark.network` — that marker is registered in `conftest.py`, beside the
fixture that reads it.

CI runs the same command on push and pull request (`.github/workflows/tests.yml`)
with no secrets, because none are needed.

**One known wart.** `.env` is gitignored and sets `JF_PROVIDER=ica`, so
`config.DEFAULT_PROVIDER` is `"ica"` locally but falls back to `"anthropic"` on a
clean checkout. The `client` fixture in `tests/test_web.py` stubs only
`ICA_API_KEY`, so on a machine without `.env`,
`TestStatus::test_reports_the_same_facts_as_doctor` fails on `key_ok`. The
workflow sets `JF_PROVIDER: ica` to paper over it. The real fix is for that
fixture to pin the provider the way `tests/test_cli.py` already does
(`monkeypatch.setattr(config, "DEFAULT_PROVIDER", ...)`), which would let the
workflow drop the variable entirely.

## Two rules that are not negotiable

### 1. The UI must never reimplement pipeline logic

`jobfinder/web.py` orchestrates. It does not build prompts, run guards, or inject
PDF metadata — it calls the same functions the CLI calls. Two copies of the
tailoring flow would eventually disagree, and the web one would be the one
nobody tested.

This is enforced, not requested.
`tests/test_web.py::TestUiCannotDriftFromCli::test_no_duplicated_pipeline_logic`
reads `jobfinder/web.py` as text and asserts that `prompts.`,
`check_fabrication` and `inject_hypersetup` do not appear in it. If you need new
behaviour in the UI, put it in the pipeline and call it from both.

### 2. The LLM classifies into a closed enum — it never computes and never branches

The architecture is a bounded model that *selects*, over a deterministic core
that *computes* every value, behind an explicit verifier. Concretely, in
`jobfinder/eligibility.py`:

- Python computes every number: required years, candidate years, title level,
  proximity delta, fit score, keyword coverage, response latency.
- The model's only job is to map a free-text qualifications block to **one token
  from a closed six-member enum** (`BANDS`). `CLASSIFY_MAX_TOKENS` is 16 —
  anything longer is treated as a refusal.
- The model cannot influence control flow. `_classify_band` is the single entry
  point, it is wrapped in `try`/`except`, and its result is admitted only by
  exact membership in `BANDS`. Prose, a number, an empty string, `None`, or a
  raised exception all resolve to `UNKNOWN`, which routes to the
  `needs_eyeball` bucket — never to a guess in either direction.
- The classifier is *injected* as a callable, so `eligibility.py` imports no LLM
  code and does no I/O. That is what makes the gate testable offline.

This is the direct answer to how the commercial tools in this category failed:
LazyApply answered "Yes" to *needs H-1B sponsorship* for a US citizen across a
whole batch; Massive leaked its own prompt into a live application; Careerflow
transposed a graduation year 2015 → 2025. Every one of those is delegated
judgement. If a change would have the model produce a value, decide a branch, or
return free text that reaches the user, it does not go in.

Background and evidence: `docs/superpowers/specs/2026-09-27-req-radar-design.md`.

## Not in scope

**The tool never submits an application.** That is a conclusion from the
evidence in `docs/research/`, not a safety default, and it is not up for
reopening without new numbers. Likewise `LinkedIn`, Naukri, Instahyre and Uber
stay refused, each with its reason recorded in `REFUSED_SOURCES` in
`jobfinder/discover/__init__.py`.
