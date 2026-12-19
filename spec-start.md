# Spec — Getting Started (spec-start)

Zero to sliced files, then zero to contributing.

## 1. Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.10 – 3.12 | CI matrix is the compatibility contract (README's "3.8+" predates the current CI reality — 3.10+ is the tested truth) |
| LLM endpoint | any HTTP API for `app/`; local Ollama for the extractor | tests never need one |
| pip | recent | |

## 2. Install

```bash
git clone https://github.com/sensation-emperor/ChaosToCode.git
cd ChaosToCode
pip install -r requirements.txt
cp .env.example .env
```

## 3. `.env` keys

| Key | Used by | Purpose |
|---|---|---|
| `LLM_API_KEY` | `app/` | bearer token for your endpoint (placeholder OK for local) |
| `LLM_ENDPOINT` | `app/` | full URL of a completion API accepting `{"prompt", "max_tokens", "temperature"}` |
| `OLLAMA_HOST` | extractor | default `http://localhost:11434` |
| `OLLAMA_MODEL` | extractor | default `qwen2.5:32b` — must be pulled locally |
| `OLLAMA_TIMEOUT` / `MAX_INPUT_FILE_SIZE_MB` | extractor | request timeout (s) / input ceiling (MB, default 50) |

## 4. Run — tool #1, the zero-copy slicer

```bash
python -m app.main --input input_data/dump.txt --output output_sliced_files/
```

With the shipped sample dump you get:

```
output_sliced_files/
├── module1.py     # def hello(): print("Hello World")
└── module2.py     # class Foo: pass
```

For your own dump, the LLM must be able to express boundaries as:

```json
[{"filename": "src/x.py", "start_marker": "### START src/x.py", "end_marker": "### END src/x.py"}]
```

The engine then slices the exact substrings — marker-to-marker content is
your file, byte for byte ([spec-engine.md](spec-engine.md) §2).

## 5. Run — tool #2, the Ollama extractor

```bash
ollama serve
ollama pull qwen2.5:32b     # or set OLLAMA_MODEL to what you have
python project_file_extractor/main.py my_dump.txt output_dir/
```

Exit codes: `0` created ≥1 file · `1` invalid input / no Ollama / model
missing / nothing extractable. The tool checks connection and model
availability before spending tokens, and falls back to regex extraction of
headings + fenced blocks when the LLM answer is unusable
([spec-engine.md](spec-engine.md) §5).

## 6. Run the tests (no LLM required)

```bash
pytest tests/ project_file_extractor/tests/ -v
```

43 tests; every LLM interaction is mocked. CI runs exactly this on 3.10 and
3.12 ([spec-ci.md](spec-ci.md)).

## 7. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Invalid JSON manifest from LLM` / `no JSON array found` | model ignored the format instructions | use a stronger model, lower temperature (already 0.0), or add JSON mode ([roadmap.md](roadmap.md) §1) |
| `Manifest entry missing required fields` | model omitted keys | retry; the entry is skipped, the rest still slices |
| `Marker not found in raw_text for X` | marker drifted (truncated dump?) | check the 10k input cap ([spec-errors.md](spec-errors.md) §5); verify markers exist verbatim |
| `Rejected unsafe output filename` | manifest tried `../` or an absolute path | by design — the path is dropped, others proceed |
| Extractor: `Cannot reach Ollama` | server not running | `ollama serve` first |
| Extractor: `Model '…' not available` | not pulled | `ollama pull <model>` or set `OLLAMA_MODEL` |
| `pytest` can't import `app` | running from the wrong cwd, or a stripped checkout | run from the repo root; `tests/__init__.py` must exist (it's the import-parity fix) |

## 8. Contributor quick-path

1. Read [plan.md](plan.md) §2 (scope: **no code generation**).
2. `pytest tests/ project_file_extractor/tests/ -v` green before/after.
3. Follow [commits.md](commits.md); new gateway behavior needs a test in
   `tests/test_security.py` or a new module test.
4. Architecture proposals go through [decisions.md](decisions.md) (ADR-CTC-2
   already covers the two-subsystem question).
