# Glossary

Terms as used in this project's documentation.

## Core concepts

**Zero-copy slicing** — file contents are extracted as the exact substring
between two markers (`raw[start:end].strip()`); the LLM never regenerates
code.

**Boundary manifest** — the JSON array the LLM produces:
`[{filename, start_marker, end_marker}, …]`; the only artifact crossing the
LLM→engine boundary.

**Marker** — an exact substring of the dump marking where a file starts or
ends; matched verbatim (first occurrence wins).

**Manifest validation** — schema check: list of dicts, all three keys
present as non-empty strings.

**Skip-and-continue** — per-entry failure semantics: a bad manifest entry
(or marker miss, or unsafe path) is logged and skipped; siblings proceed.

**Zero-copy guarantee** — content between markers is written byte-for-byte
(after whitespace strip); no re-indentation, no fence removal, no LLM
rewriting.

## Subsystems

**`app/` (zero-copy slicer)** — the package whose gateway talks to a generic
LLM endpoint; CLI `python -m app.main`.

**`project_file_extractor/`** — the Ollama-based tool; CLI
`python project_file_extractor/main.py <input> <output>`.

**BoundaryDetector** — composes the prompt (+ first 10k chars of the dump),
calls the gateway, returns the validated manifest.

**ContentSlicer** — pure manifest→files engine (no I/O).

**LLMGateway** — async httpx client; reply extraction + tolerant parsing +
schema validation.

**OllamaClient** — sync requests client for Ollama's `/api/tags` and
`/api/generate`.

**FileExtractor** — LLM-first structure/code extraction with heading-regex
and fenced-block fallbacks.

**FileCreator** — traversal-safe writer tracking created/failed files.

## LLM integration

**Reply extraction** (`extract_manifest_text`) — pulling the model text from
Ollama/OpenAI/wrapper response bodies.

**Tolerant parsing** (`parse_manifest`) — direct JSON → fence-strip →
bracket-scan; must yield a list.

**JSON mode / structured outputs** — endpoint-side output constraint
(Ollama `format: "json"` or a JSON schema); planned adoption
([roadmap.md](roadmap.md) §1).

**Prompt injection** — dump content attempting to steer the model's manifest;
blast radius bounded by the path fence ([security.md](security.md) §4).

**Temperature 0.0** — deterministic-ish sampling used for reproducible
boundary detection.

**Smoothed… (not this repo)** — n/a; that's the search engine's term.

## Safety

**Path fence** — `safe_output_path` / `FileCreator._safe_path`: rejects
absolute paths, drive letters, `..` segments, empty names; extractor adds an
abspath containment double-check.

**`validate_path_safely`** — app-side CLI path validation (charset +
traversal checks).

**Partial success** — some files written, some skipped/failed; logged, run
still exits 0 ([spec-errors.md](spec-errors.md) §1).

## Process

**Import parity** — `tests/__init__.py` packages that make plain `pytest`
resolve both suites' imports (two red CI runs were fixed by these).

**ADR** — architecture decision record ([decisions.md](decisions.md)).

**Keep a Changelog / SemVer** — changelog format and versioning policy
([changelog.md](changelog.md)).
