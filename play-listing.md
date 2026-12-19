# Play Listing — Hands-on Scenarios

Guided, self-verifying scenarios for ChaosToCode. Each play: goal, steps,
expected outcome, and the test that automates the same behavior.

## Play 1 — The sample dump (no LLM needed to understand it)

- **Goal:** see what "zero-copy" produces.
- **Steps:**
  ```bash
  pytest tests/test_integration.py::test_sample_input_data_dump -v
  ```
  …or with a live LLM:
  ```bash
  python -m app.main --input input_data/dump.txt --output out/
  ```
- **Expected:** `out/module1.py` contains exactly
  `def hello():\n    print("Hello World")`; `out/module2.py` the Foo class —
  byte-for-byte from the dump (markers stripped).
- **Automated by:** `test_sample_input_data_dump` (real file, canonical
  manifest).

## Play 2 — Relative paths survive

- **Goal:** confirm project structure is rebuilt, not flattened.
- **Steps:** craft a dump with `### START src/nested/util.py` markers → slice
  with a manifest using `"filename": "src/nested/util.py"`.
- **Expected:** `out/src/nested/util.py` exists (directories created).
- **Automated by:** `test_nested_relative_paths_are_preserved`,
  `test_manifest_to_files_end_to_end`.

## Play 3 — The traversal fence

- **Goal:** watch a malicious manifest get refused.
- **Steps:** manifest entry `{"filename": "../../evil.py", …}` → run.
- **Expected:** log line `Rejected unsafe output filename: ../../evil.py`;
  nothing outside the output dir; honest siblings still written.
- **Automated by:** `test_traversal_filenames_are_rejected` and the
  extractor's `test_integration_security_path_traversal_prevention`.

## Play 4 — LLM reply roulette (why the parser is tolerant)

- **Goal:** see the three-stage parser handle real model behavior.
- **Steps:** feed `parse_manifest` each of:
  `[{"filename": "a.py"}]` · ```` ```json\n[{"filename": "a.py"}]\n``` ```` ·
  `Here you go: [{"filename": "a.py"}] — thanks!`
- **Expected:** all three yield `[{"filename": "a.py"}]`.
- **Automated by:** `tests/test_security.py::test_parse_*`.
- **Roadmap tie-in:** JSON mode would make stage 1 always succeed
  ([roadmap.md](roadmap.md) §1).

## Play 5 — One bad entry doesn't spoil the batch

- **Goal:** skip-and-continue semantics.
- **Steps:** manifest with three entries: one valid, one whose marker is
  absent, one missing the `end_marker` field → run with any LLM (or feed the
  slicer directly).
- **Expected:** the valid file is written; two log lines explain the skips;
  exit 0.
- **Automated by:** `test_missing_marker_is_skipped_not_fatal`,
  `test_entry_missing_required_fields_is_skipped`.

## Play 6 — The extractor without mercy (fallback mode)

- **Goal:** extraction works even when the LLM fails.
- **Steps:** stop Ollama → run the extractor on a dump with `## main.py` +
  fenced code.
- **Expected:** same files as with the LLM — heading regex + fenced-block
  fallback carried it (the tool tells you Ollama is unreachable first).
- **Automated by:** `test_file_extractor.py` (fallback paths),
  `test_main.py::test_main_no_ollama_connection` (exit 1 without fallback
  being reached — connection check precedes extraction).

## Play 7 — The Ollama guard rail

- **Goal:** cheap failures before expensive ones.
- **Steps:** start Ollama with a model you *don't* pull → set `OLLAMA_MODEL`
  → run the extractor.
- **Expected:** `Model '…' not available (have: …).` → exit 1, zero tokens
  spent.
- **Automated by:** `test_main_model_not_available`.

## Play 8 — Path-traversal attack, blocked twice

- **Goal:** see both defense layers.
- **Steps:** feed the extractor a malicious doc (`## ../../../etc/passwd`)
  with an LLM mocked to return those paths.
- **Expected:** exit 1; nothing outside the output dir.
- **Automated by:** `test_integration_security_path_traversal_prevention`.

## Play 9 — The 10k boundary (know the limit)

- **Goal:** understand the input truncation.
- **Steps:** build a 30 KB dump whose files live past char 10,000 → slice.
- **Expected:** boundaries beyond the cap aren't found (markers skipped) —
  this is the documented gap the roadmap's chunking item closes
  ([roadmap.md](roadmap.md) §3; contract in [spec-errors.md](spec-errors.md) §7).

## Play 10 — Contributor onboarding path

- **Goal:** clone → green → first change.
- **Steps:**
  1. Plays 1–5. 2. `pytest tests/ project_file_extractor/tests/ -v` (43
     pass) — with **plain** `pytest`, not `python -m pytest` (they're
     equivalent here *because* of the import-parity packages).
  3. Read [plan.md](plan.md) §2 (zero-copy is the boundary) +
     [decisions.md](decisions.md) (ADR-CTC-1).
  4. Take a [roadmap.md](roadmap.md) item; gateway changes need tests at the
     parsing seam ([commits.md](commits.md)).
- **Exit:** CI green on your branch ([spec-ci.md](spec-ci.md)).
