# Commits — Convention & History

Commit conventions plus the verified development history grounding
[changelog.md](changelog.md).

## 1. Convention

Conventional Commits style: `type: imperative summary` (lowercase, no
trailing period, ≤72 chars). Types: `feat`, `fix`, `test`, `ci`, `docs`,
`chore`, `build`.

## 2. Remote-first workflow note

Changes land via the GitHub Contents API (file-by-file commits); each push
triggers CI. The gate is the **final commit of a batch**; intermediate red
runs are expected during multi-file batches (this repo's history contains a
textbook example — see §3).

## 3. Verified history (v1.0.0 → v1.1.0)

### v1.0.0 — initial implementation (2026-12-18)
`app/` package (gateway assuming raw-JSON bodies, slicer, basename-flattening
writer), the extractor's *tests* committed without their modules, CI running
only the extractor suite → **every run red** (ModuleNotFoundError on five
missing modules; later also the app suite's import failures).

### v1.1.0 — correctness, modules, tests, CI (2026-12-18)
| Commit | Message | Evidence |
|---|---|---|
| (batch) | fix: gateway parses LLM replies (ollama/openai shapes, fenced json); preserve relative output paths; implement extractor modules its tests import; repair invalid test_integration quoting; add 23 app tests | 13 files, `22433d3`…`6b8e52c` — first attempts 404'd (wrong active account) until the push ran as `sensation-emperor` |
| (batch) | ci: run both test suites (app + extractor) on Python 3.10 and 3.12 | `6073e18` → **run [50318778973](https://github.com/sensation-emperor/ChaosToCode/actions/runs/50318778973): failure** — `No module named 'app'` under plain pytest |
| (batch) | fix: make tests a package so plain pytest resolves app imports (CI parity) | `13c020c` → **run [50319067603](https://github.com/sensation-emperor/ChaosToCode/actions/runs/50319067603): failure** — app suite green, extractor still broken (`No module named 'file_extractor'`) |
| (batch) | fix: make extractor tests a package so plain pytest resolves flat imports | `d1078a9` → **run [50319288521](https://github.com/sensation-emperor/ChaosToCode/actions/runs/50319288521): success** — 43 tests green on both Pythons |

### Documentation restoration (2026-12-19)
`docs:` batch adding the 22-file documentation system with README
cross-links. Gate: both suites (43 tests) must stay green after the push.

## 4. Lessons encoded

1. **Multi-account push hygiene** — the first push attempt 404'd because the
   active `gh` account was Arvind; the repo lives under sensation-emperor.
   Account switching is now an explicit pre-push step for cross-account
   repos ([commits.md] practice; also why docs record the owning account).
2. **Test suites are contracts even when broken** — the extractor's committed
   tests defined exact module contracts; implementing to those contracts (not
   rewriting the tests) preserved the original design intent. Only
   `test_integration.py`'s *syntax* was repaired (triple-quote clash), with
   identical semantics.
3. **Diagnose red runs one at a time** — the two import-parity failures were
   separate bugs (repo-root path, then subdir path); each fix was verified
   locally under *plain pytest* (CI parity) before pushing.
4. **Declared-vs-shipped honesty** — the README's retry/tenacity claim was
   aspirational; docs now mark it as a roadmap item with the dependency
   already present ([spec-errors.md](spec-errors.md) §5).

## 5. Pending maintainer decisions (recorded, not acted on)

- Root `dump.txt` (145 KB, unreferenced): move under `input_data/` or delete
  — [roadmap.md](roadmap.md) §6.
- Release tagging + packaging: ADR-CTC-5.
- Unused dependency pruning (`tenacity` reserved for retries; `typer`,
  `rich`, `ollama` currently unused): maintenance bucket.

## 6. Documentation commits

Docs land as `docs:` commits. Docs-only batches must not touch `app/`,
`project_file_extractor/`, or test files — CI (43 tests) is the
no-regression guard on every docs push ([spec-ci.md](spec-ci.md)).
