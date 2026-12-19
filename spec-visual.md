# Spec — Visual (spec-visual)

Presentation standards: CLI/log output, docs diagrams, and naming.

## 1. Log output contract (JSON lines)

Every log record is one JSON object:

```json
{"timestamp": "2026-12-18 13:05:54,001", "level": "INFO", "module": "app.main", "message": "Sliced 2 files from input text."}
```

| Rule | Detail |
|---|---|
| One logger per module | `get_logger(__name__)` |
| Level | INFO default |
| Destination | stdout only |
| Format keys | timestamp, level, module, message — fixed order |
| Interpolation | user data (filenames, markers) passes through inside `message` |

Canonical event sequence for a successful slicer run: `Successfully read the
input file.` → `Obtained JSON manifest with boundaries from LLM.` → `Sliced N
files from input text.` → `Successfully wrote extracted files to: {dir}` —
grep-friendly and asserted by integration coverage of the code path.

## 2. CLI text output (extractor)

Plain ASCII lines, lowercase-start, sentence-phrased:

```
Created 3 file(s): src/__init__.py, src/main.py, requirements.txt
Failed to extract 1 file(s): src/broken.py
```

Errors precede summary lines and name the exact guard that fired
([spec-ux.md](spec-ux.md) §3). Exit codes: 0 success, 1 failure.

## 3. Documentation diagrams

- `flowchart LR` for the slicer pipeline (input → validation → I/O →
  detector ⇄ LLM → manifest → slicer → output) — matching the README's
  original diagram, kept accurate to the code.
- No sequence diagrams needed: both CLIs are linear flows; tables carry the
  branching logic.
- Tables over prose for option/config/shape catalogs.

## 4. Naming conventions

| Kind | Convention | Examples |
|---|---|---|
| Modules | snake_case | `boundary_detector.py`, `llm_gateway.py` |
| Classes | PascalCase | `LLMGateway`, `BoundaryDetector`, `ContentSlicer`, `OllamaClient`, `FileCreator` |
| Functions | snake_case | `post_boundary_request`, `safe_output_path`, `validate_json_manifest` |
| Env keys | UPPER_SNAKE | `LLM_ENDPOINT`, `OLLAMA_MODEL` |
| Wire fields | snake_case | `start_marker`, `end_marker`, `filename` |
| Docs files | kebab-case | `spec-engine.md`, `research-log.md` |

## 5. Numbers & counts

- File/entry counts as integers ("Sliced 2 files…", "Created 3 file(s)").
- Sizes in bytes where reported; no locale grouping.
- Marker strings quoted with `!r`-style reprs in log messages for
  whitespace-visibility.

## 6. Badges (README header)

| Badge | Source |
|---|---|
| CI workflow | GitHub Actions badge (branch=main) |
| License | MIT shield (Shields) |

## 7. Documentation voice

- Present tense, direct ("The gateway extracts…"); the zero-copy promise
  ("the LLM never rewrites code") stated in every user-facing doc.
- Statuses exactly: **Implemented**, **Planned**, **Proposed**, **Out of
  scope** ([plan.md](plan.md), [decisions.md](decisions.md)).
- The two tools are never conflated: docs always say which subsystem a
  statement applies to ([spec-start.md](spec-start.md) §4 table).
