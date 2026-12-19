# Spec — Delivery (spec-delivery)

Packaging, release process, and distribution for the two-tool repository.

## 1. Packaging shape

| Aspect | Value |
|---|---|
| Distribution | source repository (clone & pip install) |
| Entry points | `python -m app.main` · `python project_file_extractor/main.py` (positional args) |
| Dependencies | `requirements.txt` — requests, python-dotenv, tenacity, typer, rich, ollama, httpx, pytest, pytest-cov (floored where pinned) |
| Python | 3.10–3.12 (CI matrix; the README's "3.8+" predates the tested reality) |
| Package data | none (pure code + one sample dump) |

Not a wheel today; the repo has no `pyproject.toml` — packaging metadata is
**proposed** via [decisions.md](decisions.md) ADR-CTC-5 (which also resolves
the two-tools-one-distribution question: console scripts `chaostocode` and
`project-file-extractor`).

## 2. Dependency notes

| Dependency | Used by | Note |
|---|---|---|
| `httpx` (+http2) | `app/` gateway | async client; HTTP/2 enabled |
| `python-dotenv` | both configs | `.env` loading |
| `requests` | extractor client | sync Ollama HTTP |
| `tenacity` | *declared, not yet imported* | reserved for the roadmap retry item — honest note in [plan.md](plan.md) §2 |
| `typer`, `rich` | declared | argparse is what actually parses today; future CLI polish candidates |
| `ollama` | declared | the extractor speaks raw HTTP to `/api/*`; the SDK is an alternative, not required |
| `pytest`, `pytest-cov` | tests | |

## 3. Environment & secrets

| Secret | Where | Discipline |
|---|---|---|
| `LLM_API_KEY` | `.env` / env vars | never committed (`.gitignore` covers `.env`); never logged |
| Endpoint URL | same | may embed tokens for some providers — treat as secret |

`.env.example` ships the slicer's keys; the extractor's Ollama keys are
documented in [spec-start.md](spec-start.md) §3.

## 4. Deployment patterns

| Pattern | Fit |
|---|---|
| Laptop CLI (primary) | clone + pip install -r requirements.txt |
| CI | exactly the supported path — both suites run there without any LLM |
| Scripted pipelines | exit codes + JSON logs make both tools composable |
| Container | trivial (python-slim + requirements); not shipped (scope) |

## 5. Release process (checklist)

1. Both suites green on 3.10/3.12 ([spec-ci.md](spec-ci.md)).
2. [changelog.md](changelog.md) updated with date + compare link.
3. Tag + GitHub release `vX.Y.Z` — **proposed to start** (no tags yet;
   [decisions.md](decisions.md) ADR-CTC-5).
4. Docs cross-links intact; topics refreshed.

## 6. Compatibility

- Python floor moves only with a CI-matrix change + changelog note.
- The manifest JSON schema is the external interface — adding fields is
  additive; changing the meaning of existing fields is breaking (MAJOR).
- Extractor CLI is positional-args; any flag-ification should keep the
  positional form working or bump MAJOR.

## 7. Artifacts inventory

| Artifact | Location |
|---|---|
| Slicer package | `app/` (10 files) |
| Extractor tool | `project_file_extractor/` (5 modules + 4 test files) |
| Tests | 43 total across both |
| Sample corpus | `input_data/dump.txt` (+ the stray root `dump.txt`, roadmap §6) |
| CI | `.github/workflows/ci.yml` |
| Docs | this 22-file system |
| Community files | LICENSE (MIT), CONTRIBUTING.md, SECURITY.md, bug_report template, dependabot config |

## 8. Rollback

No published artifacts ⇒ rollback = checkout an earlier commit. A future tag
makes that addressable ([decisions.md](decisions.md) ADR-CTC-5).
