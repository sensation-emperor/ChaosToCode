# Spec — UX (spec-ux)

CLI experience for both tools: output contract, feedback, and failure
communication.

## 1. Audiences

| Persona | Tool | Need |
|---|---|---|
| Developer recovering a dump | slicer | point at a file, get the project out; know exactly what failed |
| Ollama tinkerer | extractor | same, against a local model |
| Contributor | both | deterministic output to assert against |

## 2. Output contract (slicer)

- **Progress** (JSON log lines): "Successfully read the input file." →
  "Obtained JSON manifest with boundaries from LLM." → "Sliced N files from
  input text." → "Successfully wrote extracted files to: …"
- **Per-entry problems** are log lines, not aborts: "Marker not found in
  raw_text for {name}", "Manifest entry missing required fields: {item}",
  "Rejected unsafe output filename: {name}".
- **Fatal** problems: the log + `exc_info` traceback + exit 1 — a stack trace
  is appropriate for a CLI failing at setup.

## 3. Output contract (extractor)

| Situation | Output | Exit |
|---|---|---|
| Success | `Created N file(s): a.py, src/b.py` (+ `Failed to extract M file(s): …` if partial) | 0 |
| No Ollama | `Cannot reach Ollama - is 'ollama serve' running?` | 1 |
| Model missing | `Model 'qwen2.5:32b' not available (have: …).` | 1 |
| Invalid input | `Invalid input file: <path>` | 1 |
| Empty structure | `No file structure could be extracted from the document.` | 1 |
| Nothing written | `Extraction failed: no files could be written.` | 1 |

Failures are printed **before** tokens are spent (connection/model checks
precede extraction) — the cheapest feedback is the earliest.

## 4. Feedback principles

1. **The LLM is a component, not an oracle** — every LLM failure path lands
   in a deterministic fallback or a clear exit, never a partial silent
   success ([spec-engine.md](spec-engine.md) §5).
2. **Skipped ≠ failed** — one bad manifest entry logs and continues; the
   summary reflects what actually happened.
3. **Names printed are names written** — post-sanitization paths in success
   messages; rejected paths quoted verbatim in warnings.
4. **No interactive prompts** — both tools are script-friendly; everything is
   flags + positional args.

## 5. Error-message style

Lowercase-start, specific, no trailing period — e.g. `need…`, `Marker not
found in raw_text for module2.py: substring not found`. Messages are
asserted in tests where behavior matters ([spec-errors.md](spec-errors.md)
§6).

## 6. UX anti-goals (scope)

No progress bars (the LLM call is the only slow step and it's one call), no
colors, no interactive confirmation before writing (dry-run is the roadmap's
answer), no JSON output mode. The CLI is a pipe-friendly batch tool
([plan.md](plan.md) §2).
