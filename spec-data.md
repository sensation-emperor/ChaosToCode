# Spec — Data (spec-data)

The manifest (the interface between LLM and engine), the output layout, and
the sample corpus.

## 1. The boundary manifest

The single artifact the LLM produces and the engine consumes:

```json
[
  {
    "filename": "src/utils/helper.py",
    "start_marker": "### START src/utils/helper.py",
    "end_marker": "### END src/utils/helper.py"
  }
]
```

| Field | Meaning | Validation |
|---|---|---|
| `filename` | relative output path (may contain `/`) | must be non-empty string; sanitized at write time (`safe_output_path`) |
| `start_marker` | exact substring marking content start | non-empty string; **must appear verbatim in the dump** |
| `end_marker` | exact substring marking content end | non-empty; searched *after* start |

`validate_json_manifest` requires: a list; every entry a dict containing all
three keys as non-empty strings. Anything else → gateway raises → CLI exits
1.

## 2. Slicing semantics

```
start_idx = raw.index(start_marker) + len(start_marker)
end_idx   = raw.index(end_marker, start_idx)
content   = raw[start_idx:end_idx].strip()
```

- Content is **everything between the markers**, stripped of surrounding
  whitespace — the markers themselves are not part of the file.
- First occurrence wins (duplicate markers slice the earliest span —
  tested).
- Missing markers → entry skipped (logged), never fatal.
- The `.strip()` is the only transformation: **zero-copy** means no
  re-indentation, no fence removal, no code "fixing" ([plan.md](plan.md) §1).

## 3. Output layout

```
output_sliced_files/            # --output (created if missing)
├── module1.py                  # from a flat manifest entry
└── src/
    └── nested/
        └── util.py             # relative paths preserved
```

- Written via `write_output_files` → `safe_output_path(output_dir, filename)`:
  - rejects: absolute paths, drive letters (`:`), any `..` segment, empty
    names;
  - preserves: forward-slash relative structure (directories auto-created).
- Written through `_write_file` (parent mkdir + utf-8 write), off-thread via
  the executor; per-file failures are logged, siblings continue.
- Traversal is integration-tested: a manifest containing `../../evil.py`
  writes nothing outside the output dir ([security.md](security.md) §3).

## 4. The sample corpus (`input_data/dump.txt`)

```
This is a dump file.

### START module1.py
def hello():
    print("Hello World")
### END module1.py

Some random text.

### START module2.py
class Foo:
    pass
### END module2.py
```

Canonical manifest (hard-coded in the integration test):

```json
[
  {"filename": "module1.py", "start_marker": "### START module1.py", "end_marker": "### END module1.py"},
  {"filename": "module2.py", "start_marker": "### START module2.py", "end_marker": "### END module2.py"}
]
```

`test_sample_input_data_dump` slices this real file and asserts both outputs
exist — the docs' worked example and the repo's smoke corpus are the same
bytes.

## 5. Root `dump.txt` (the stray artifact)

A 145 KB file sits at the repo root, distinct from the sample. It is **not
referenced by any code or test** — almost certainly a real working dump
committed accidentally. Docs treat it as an operator artifact; removal is a
maintainer decision recorded on the roadmap ([roadmap.md](roadmap.md) §6) —
a docs pass doesn't delete data.

## 6. Extractor-side data flow (tool #2)

| Stage | Input → Output |
|---|---|
| Structure extraction | dump → list of file paths (LLM reply lines, or `#`/`##` heading regex fallback) |
| Code extraction | dump + path → code string (LLM reply cleaned of fences, or heading-section fenced block, or raw section text) |
| Write | path + code → file (same traversal refusal as `app/`, plus an `abspath` containment double-check in `FileCreator`) |

The extractor's headings regex recognizes `#{1,6} <path>` lines whose path
contains a dot; fenced blocks are extracted per-section
([spec-engine.md](spec-engine.md) §5).

## 7. Encoding

All I/O is UTF-8 explicit (`open(..., encoding="utf-8")` both directions);
markers and filenames are compared as decoded strings. No BOM handling —
dumps are expected to be plain UTF-8 ([spec-i18n.md](spec-i18n.md) §2).
