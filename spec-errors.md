# Spec — Errors (spec-errors)

Error-handling model: LLM failures, manifest problems, filesystem refusals,
and the exit-code contract.

## 1. Error taxonomy

| Layer | Kind | Mechanism |
|---|---|---|
| CLI setup | invalid paths / missing input | `ValueError`/`FileNotFoundError` → logged + exit 1 |
| LLM transport | HTTP status errors, timeouts, connection failures | logged (status + body excerpt) → re-raised → exit 1 |
| LLM shape | unsupported body, no completion text | `ValueError` from `extract_manifest_text` |
| Manifest | non-array / schema-invalid | `ValueError` from `parse_manifest` / `validate_json_manifest` |
| Slicing | marker not found, missing fields | **skipped** (log + continue) — per-entry, never fatal |
| Filesystem write | traversal/absolute paths | filename rejected (logged), sibling writes continue |
| Filesystem write | I/O error on one file | logged via gather results, siblings continue |

Two-tier rule (same as the org's other repos): **transport/protocol faults
are fatal; per-entry data problems are skipped** — a dump with one bad
manifest entry still yields the other files.

## 2. Validation catalog (extractor)

| Guard | Trigger | Result |
|---|---|---|
| Empty/whitespace prompt | `generate(prompt="  ")` | `ValueError` |
| Temperature out of range | `temperature=2` | `ValueError` |
| Input file missing | `validate_input_file` | CLI exit 1 |
| Wrong extension | not `.txt`/`.md` | exit 1 |
| Oversized input | > `MAX_INPUT_FILE_SIZE_MB` | exit 1 |
| Empty/whitespace dump | `read_input_file` → None | exit 1 |
| Ollama unreachable | `check_connection` false | exit 1 |
| Model unavailable | not in `list_models` | exit 1 |

## 3. The manifest failure ladder (slicer)

1. HTTP fails → fatal.
2. Body shape unknown → fatal (`unsupported LLM response shape`).
3. No completion text → fatal.
4. JSON parse fails at all three tolerance levels → fatal
   (`no JSON array found in LLM reply`).
5. Parses but schema-invalid → fatal (`Invalid JSON manifest from LLM`).
6. Valid manifest, bad entries → **skipped individually** (three distinct
   skip reasons: missing fields, marker not found, unsafe filename).

Rationale: 1–5 mean the LLM contract failed (deterministic engine has
nothing to do); 6 means one file's boundaries are bad — the other files are
still perfectly recoverable ([decisions.md](decisions.md) ADR-CTC-2).

## 4. Filesystem refusal semantics

`safe_output_path` / `FileCreator._safe_path` reject:

| Input | Why rejected |
|---|---|
| `/etc/passwd`, `C:\x`, `C:/x` | absolute / drive |
| `../evil.py`, `a/../../b` | traversal segment |
| `""`, non-string | type |
| (extractor) resolved path outside output root | containment double-check |

Refusals log `Rejected unsafe output filename: …` and continue — one
malicious entry cannot abort the honest rest of a manifest. Integration
tests prove nothing lands outside the output dir
(`test_traversal_filenames_are_rejected`,
`test_integration_security_path_traversal_prevention`).

## 5. Honest capability note (retry/timeouts)

The README historically claimed "retry/timeout handling (`tenacity`…)". The
shipped gateway has **timeouts** (10 s/5 s httpx) but is **single-shot** —
no retries. The docs distinguish implemented vs. declared-and-pending, and
the retry item is on the roadmap with its test design
([roadmap.md](roadmap.md) §2). Same honesty pattern the org's PFT docs used
for its test-count correction.

## 6. Message change policy

Behavior-asserting tests pin exact substrings where semantics matter
("live datanodes"-style checks don't exist here, but schema/parsing error
types and exit codes are pinned). Wording changes ride with their asserting
tests in the same commit ([commits.md](commits.md) §4).

## 7. Known gaps (documented, roadmap)

| Gap | Path |
|---|---|
| 10k-char input truncation is silent | roadmap §3 (chunking or explicit error) |
| No retries on transient LLM failures | roadmap §2 |
| Per-file write failures don't fail the run | documented partial-success semantics ([spec-backend.md](spec-backend.md) §2); a `--strict` flag is a candidate |
| Root `dump.txt` stray artifact | maintainer decision, roadmap §6 |
