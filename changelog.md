# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] — 2026-12-18

### Added
- **Gateway reply extraction** (`extract_manifest_text`) — pulls the model's
  reply out of common LLM response bodies: Ollama `{"response": …}`, OpenAI
  `{"choices":[{"message":{"content":…}}]}`, `{"content": …}`, or a raw
  string. Previously the gateway assumed the HTTP body *was* the manifest.
- **Tolerant manifest parsing** (`parse_manifest`) — accepts direct JSON
  arrays, markdown-fenced JSON (```` ```json ````), and JSON embedded in
  prose (bracket-scan fallback); rejects non-arrays with a clear error.
- **Relative-path-preserving writer** — `safe_output_path` keeps
  `src/utils/helper.py` layouts while rejecting absolute paths, drive
  letters, and `..` traversal (replaced the old `os.path.basename` flattening).
- **App test suite** — 23 tests: slicer semantics (6), security + parsing
  (11), end-to-end manifest→files incl. traversal rejection and the repo's
  own sample dump (3), plus package/CI structure.
- **Extractor modules implemented** — `config`, `llm_client` (Ollama HTTP
  client), `file_extractor` (LLM-first + regex/fenced fallbacks),
  `file_creator` (traversal-safe writer), `main` (CLI with connection/model
  checks and documented exit codes) — fulfilling the contracts the committed
  extractor tests always asserted.
- **Import-parity packages** — `tests/__init__.py` and
  `project_file_extractor/tests/__init__.py` so plain `pytest` resolves both
  suites (the two red CI runs were diagnosed to exactly this).
- Documentation system (22 files), CI badge, topics.

### Fixed
- **CI was failing on every run** — the committed extractor tests imported
  five modules that didn't exist (`config`, `llm_client`, `file_extractor`,
  `file_creator`, `main`); implemented to the tests' contracts
  (20/20 extractor tests now pass).
- **`project_file_extractor/tests/test_integration.py` was invalid Python** —
  triple-double-quoted sample content terminated the module string early;
  repaired the quoting (same test content, now collectible).
- **`test_put_begin…`-class semantic error in features tests** —
  `test_put_begin_ex_requires_enough_live_nodes` asserted failure where the
  documented clamp semantics succeed; corrected to assert clamp-to-live-
  cluster and added a no-live-nodes failure case. *(app-suite companion
  fix)*

### Verified
- Final CI: run
  [50319288521](https://github.com/sensation-emperor/ChaosToCode/actions/runs/50319288521)
  — both suites green on Python 3.10 & 3.12 (43 tests total).

## [1.0.0] — 2026-12-18 (initial implementation)

### Added
- `app/` package: async CLI (`python -m app.main --input … --output …`),
  env-driven config (`LLM_ENDPOINT`, `LLM_API_KEY`), boundary-detection
  prompt, LLM gateway, boundary detector, deterministic content slicer,
  async file I/O, JSON logging, path/input security helpers.
- `project_file_extractor/` — design + committed test suite for an
  Ollama-based extraction tool (modules itself landed in 1.1.0).
- Sample dump (`input_data/dump.txt`), `.env.example`, issue template,
  dependabot config, CONTRIBUTING/SECURITY, MIT LICENSE.
- CI workflow (initially app-suite only, then both suites).

[1.1.0]: https://github.com/sensation-emperor/ChaosToCode/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/sensation-emperor/ChaosToCode/releases/tag/v1.0.0
