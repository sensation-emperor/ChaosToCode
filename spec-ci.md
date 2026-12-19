# Spec — CI (spec-ci)

Continuous integration design and the definition of green.

## 1. Pipeline (`.github/workflows/ci.yml`)

```yaml
triggers:  push → main, pull_request → main, workflow_dispatch
permissions: contents: read

jobs:
  test (matrix: python 3.10, 3.12, fail-fast: false)
    - checkout
    - setup-python
    - pip install -r requirements.txt
    - Run app package tests:   pytest tests/ -v
    - Run extractor suite:     pytest project_file_extractor/tests/ -v
```

Green run: [50319288521](https://github.com/sensation-emperor/ChaosToCode/actions/runs/50319288521)
— 23 app tests + 20 extractor tests on both Python versions.

## 2. Gates and why each exists

| Gate | Catches |
|---|---|
| app suite (23) | slicer/security/gateway-parsing regressions; traversal refusal; sample-dump round-trip |
| extractor suite (20) | extraction semantics, Ollama client contract, CLI exit codes, write containment |
| ×{3.10, 3.12} | version-specific behavior |

**No lint gate yet** — flake8 is not in the pipeline (the other repos in this
org run it). Candidate on the roadmap maintenance bucket; the codebase
passes max-line-100 informally but it isn't enforced.

## 3. Import-parity story (why two `__init__.py` files matter)

Two CI failures were diagnosed to Python path semantics:
1. `ModuleNotFoundError: No module named 'app'` — plain `pytest` doesn't put
   cwd on `sys.path` (only `python -m pytest` does). Fix: `tests/__init__.py`
   makes `tests` a package → pytest inserts the **repo root**.
2. `No module named 'file_extractor'` — same class, for the extractor's flat
   imports. Fix: `project_file_extractor/tests/__init__.py`.

Both fixes are now load-bearing: deleting either breaks CI. Documented in
[commits.md](commits.md) §3 and enforced by the suite itself.

## 4. Test portfolio (43 tests)

| Suite | Count | Coverage |
|---|---|---|
| `tests/test_slicer.py` | 6 | marker slicing, relative paths, skip semantics, first-occurrence |
| `tests/test_security.py` | 11 | path validation, sanitization, manifest schema, reply extraction (4 shapes), manifest parsing (fences, prose, rejects) |
| `tests/test_integration.py` | 3 | manifest→files e2e, traversal rejection, sample-dump round-trip |
| `project_file_extractor/tests/test_file_extractor.py` | 3 | structure+code extraction LLM/fallback, fence cleaning |
| `project_file_extractor/tests/test_llm_client.py` | 3 | init/connection, model listing, generate + validation errors |
| `project_file_extractor/tests/test_main.py` | 10 | input validation matrix, read, Ollama-absent/model-missing/success/invalid CLI paths |
| `project_file_extractor/tests/test_integration.py` | 3 | full workflow, partial failure, path-traversal prevention |

Every LLM interaction is mocked — CI never needs an endpoint
([spec-start.md](spec-start.md) §6).

## 5. Design decisions

- **Both suites, two steps** — separate steps give separate red/green signals
  per subsystem ([plan.md](plan.md) NFR-4).
- **No LLM service in CI** — determinism and zero cost; the gateway/clients
  are tested at their parsing/validation seams.
- **No lint/format gate** — noted gap, roadmap candidate.
- **fail-fast: false** — both versions always report.

## 6. Extending CI (proposed, not promised)

| Candidate | Value | Cost |
|---|---|---|
| flake8 gate | parity with the org's other repos | trivial |
| `--cov` reporting | visibility on gateway/fallback branches | pytest-cov already declared |
| Markdown link check | docs integrity (22-file system) | tiny action |

Tracked on the [roadmap](roadmap.md) maintenance bucket.
