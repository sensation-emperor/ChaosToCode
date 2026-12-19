# Roadmap

Future work for **ChaosToCode**, strictly within the declared scope: an LLM-
assisted, zero-copy slicer that turns raw text dumps into structured files.
Items close gaps within that scope; anything that turns it into a code
generator or a persistent index service is a plan revision.

Legend: 🔎 researched (see [research-log.md](research-log.md)) · 🧪 test strategy known · 📄 spec exists

## Next (v1.1.0) — LLM robustness (the top gap)

### 1. Structured-output / JSON-mode support 🔎🧪📄
Today the gateway parses *hoping* the model returns clean JSON. Ollama
(and OpenAI-compatible endpoints) can **constrain** output: `format: "json"`
or a full JSON schema on `/api/generate`
([Ollama generate API](https://docs.ollama.com/api/generate),
[structured outputs](https://docs.ollama.com/capabilities/structured-outputs)).
Plan: accept a `format` option on the gateway; when the endpoint is Ollama
-shaped, pass `format` with the manifest schema; keep the tolerant parser as
fallback for endpoints without the feature.
- Tests: gateway unit tests with `format` in payload; live-shape mock.
- Effect: turns "usually parses" into "constrained", removing the primary
  failure mode.

### 2. Retry with exponential backoff 🧪📄
The README's capability table has promised retry/timeout handling (`tenacity`
is already a dependency!) — the shipped gateway is single-shot with a 10 s
timeout. Honor the promise: retry transient failures (connect/timeouts/5xx)
3× with backoff; never retry 4xx or manifest-validation failures.
- Tests: mocked `AsyncClient.post` failing twice then succeeding.
- Keep single-shot semantics for validation errors (deterministic engine
  contract, [spec-errors.md](spec-errors.md) §5).

### 3. Prompt hardening for large dumps 🧪
`detect_boundaries` truncates input to the first 10,000 chars today — dumps
beyond that are silently un-slicable. Add: chunked boundary detection with
offset-aware manifests (markers stay unique per chunk), or an explicit
"dump too large" error with guidance. Choose one, document it, test it.
- Tests: 30 KB synthetic dump → either full coverage or a clean error.

## Later (v1.2.0) — usability within scope

### 4. Dry-run mode 🧪📄
`--dry-run` prints the resolved file list + byte counts without writing —
lets users review an LLM manifest before trusting it with writes.
- Tests: dry-run writes nothing (tmp_path stays empty), list is correct.

### 5. Manifest file input/output 📄
`--manifest-out` (save the LLM manifest for audit/replay) and
`--manifest-in` (re-slice from a saved manifest without calling the LLM at
all) — the second makes the deterministic engine independently usable and is
pure plumbing over existing functions.
- Tests: round-trip save → load → identical slicing.

### 6. Root `dump.txt` cleanup decision 📄
The repo root carries a 145 KB `dump.txt` (a real working artifact, distinct
from `input_data/dump.txt`). Either move it under `input_data/` (renamed) or
remove it — maintainer decision, recorded in [commits.md](commits.md) §5.

## Explicitly out of scope (do not add without a plan revision)

Code generation/repair of file contents · persistent index/database ·
watch-mode directory scanning · GUI/web front end · non-text formats ·
multi-model orchestration.

## Release checklist (every version)

1. CI green (both suites, 3.10/3.12) — [spec-ci.md](spec-ci.md)
2. [changelog.md](changelog.md) updated (Keep a Changelog)
3. Version bumped (packaging metadata is proposed via ADR-CTC-5)
4. [commits.md](commits.md) convention respected; docs cross-links intact
