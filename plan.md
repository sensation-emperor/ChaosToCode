# CTC — Project Plan

**ChaosToCode: Zero-Copy Slicer** — a Python CLI tool that uses an LLM to
detect file boundaries in raw text dumps and slices the original content into
structured project files **without regenerating code**.

> Status: **Implemented & verified** — 43 pytest cases (23 app + 20
> extractor) green on Python 3.10/3.12, CI passing. See [roadmap.md](roadmap.md)
> for future work and [decisions.md](decisions.md) for reasoning.

---

## 1. Objectives

1. **Solve the "LLM dump" problem**: concatenated project listings
   (transcripts, chat exports, scraped docs) need to become real files again —
   without asking an LLM to regenerate (and hallucinate) the code.
2. **Keep the LLM in a narrow role**: it only identifies boundary markers; a
   deterministic Python engine does the slicing. Zero-copy = the bytes between
   markers are the file.
3. **Fail safe**: validation at every boundary (paths, manifests, markers);
   traversal structurally blocked.

## 2. Scope

### In scope
- `app/` — the zero-copy slicer: config, prompts, LLM gateway (async httpx,
  reply extraction + manifest parsing), boundary detector, content slicer,
  safe file I/O, JSON logging, path validation. CLI: `python -m app.main`.
- `project_file_extractor/` — a second, Ollama-based extraction tool with its
  own CLI and tests (LLM-first structure/code extraction with regex
  fallbacks, safe FileCreator).
- Tests for both subsystems; CI on Python 3.10/3.12.

### Out of scope (explicitly)
- **Code generation** — the tool never asks the LLM to write file contents.
- **Index persistence / incremental slicing** — one dump in, files out.
- **GUI / web front end**.
- **Multi-format parsing** (zip, notebooks) — plain text dumps only.
- **Automatic retry/backoff on LLM calls** — single attempt + hard failure is
  the current contract (retry-with-backoff is listed in the README as a
  capability of the gateway family; the shipped gateway documents single-shot
  — see [spec-errors.md](spec-errors.md) §5 for the honest distinction).

## 3. Functional requirements (as implemented)

| # | Requirement | Status | Verified by |
|---|---|---|---|
| FR-1 | Slice raw text between manifest markers into files | Implemented | `tests/test_slicer.py` (6 cases) |
| FR-2 | Preserve relative paths in output (`src/utils/helper.py`) | Implemented | `test_nested_relative_paths_are_preserved`, `test_integration.py::test_manifest_to_files_end_to_end` |
| FR-3 | Block path traversal / absolute output paths | Implemented | `test_traversal_filenames_are_rejected` |
| FR-4 | Marker-miss / malformed entries skipped without aborting | Implemented | `test_missing_marker_is_skipped_not_fatal`, `test_entry_missing_required_fields_is_skipped` |
| FR-5 | Extract model reply text from Ollama/OpenAI-style bodies | Implemented | `tests/test_security.py` (`extract_manifest_text` cases) |
| FR-6 | Parse JSON manifest from fenced/prose-wrapped replies | Implemented | `parse_manifest` cases |
| FR-7 | Validate manifest schema (list of dicts, required keys, non-empty) | Implemented | `validate_json_manifest` cases |
| FR-8 | Slice the repo's own sample dump end-to-end | Implemented | `test_sample_input_data_dump` |
| FR-9 | Extractor: Ollama connection + model checks; CLI exit codes | Implemented | `project_file_extractor/tests/test_main.py` (10 cases) |
| FR-10 | Extractor: LLM-first extraction with regex/fenced-block fallbacks | Implemented | `tests/test_file_extractor.py` |
| FR-11 | Extractor: refuse writes outside output root | Implemented | `test_integration_security_path_traversal_prevention` |
| FR-12 | Async I/O (read/write via executor) | Implemented | `app/utils/file_io.py`; exercised by integration tests |

## 4. Non-functional requirements

| # | Requirement | Approach |
|---|---|---|
| NFR-1 | Deterministic engine, testable without an LLM | `ContentSlicer` and `write_output_files` are pure; LLM is mocked in tests |
| NFR-2 | Structured JSON logging | single formatter, stdout |
| NFR-3 | Bounded resources | markers are `str.index` searches (no regex backtracking); output caps by input size |
| NFR-4 | Two-subsystem layout kept honest | each subsystem has its own tests and entrypoint; CI runs both |
| NFR-5 | CI on 3.10/3.12 | both suites green — the import-path parity fixes are part of history ([commits.md](commits.md)) |

## 5. Architecture at a glance

```mermaid
flowchart LR
    Input["Raw Text Dump (input_data/dump.txt)"] --> Sec["Path & Input Validation"]
    Sec --> IO["Async File Reader"]
    IO --> Detector["BoundaryDetector"]
    Detector <--> LLM["LLMGateway (httpx, async)"]
    Detector --> Manifest["JSON Boundary Manifest"]
    Manifest --> Slicer["ContentSlicer (deterministic)"]
    Slicer --> Out["Extracted Project Files"]
```

Two subsystems, one mission:
- **`app/`** — gateway talks to a generic LLM endpoint (`LLM_ENDPOINT` +
  bearer key); slicing is marker-exact.
- **`project_file_extractor/`** — talks to local Ollama; extraction is
  LLM-first with deterministic fallbacks.

Details: [spec-engine.md](spec-engine.md) (both engines), [spec-backend.md](spec-backend.md)
(CLIs & APIs), [spec-data.md](spec-data.md) (manifest & output).

## 6. Milestones

| Milestone | Status |
|---|---|
| M1 — `app/` package: gateway, detector, slicer, I/O, security, logging | Done (initial) |
| M2 — Sample dump + CLI | Done (initial) |
| M3 — Extractor test suite landed (imports broken at the time) | Done→fixed |
| M4 — Gateway reply extraction + manifest parsing (real LLM shapes) | Done (fix) |
| M5 — Relative-path-preserving safe writer | Done (fix) |
| M6 — Extractor modules implemented to their tests' contracts; invalid test_integration repaired | Done (fix) |
| M7 — 23 app tests + import-parity fixes; CI green on 3.10/3.12 | Done |
| M8 — Release tag + PyPI-style packaging | Proposed — [decisions.md](decisions.md) ADR-CTC-5 |
| M9 — Retry/backoff policy for LLM calls | Planned — [roadmap.md](roadmap.md) |

## 7. Risks & mitigations

| Risk | Mitigation |
|---|---|
| LLM returns unparseable manifest | three-stage parsing (direct → fence-strip → bracket-scan) + schema validation; hard failure with logged cause |
| Manifest markers not found | entry skipped + logged; rest of manifest still processed |
| Path traversal in manifest filenames | `safe_output_path` rejects absolute/`..`/drive paths; integration-tested |
| Subsystem confusion (two CLIs) | docs separate them explicitly ([spec-start.md](spec-start.md) §4); structure section labels each |
| Stray root `dump.txt` (145 KB) | noted in [commits.md](commits.md) §5 as candidate cleanup — not removed during a docs pass |
