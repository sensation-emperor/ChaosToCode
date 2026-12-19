# Spec — Engine (spec-engine)

The two subsystems' engines: LLM manifest generation + deterministic slicing
(`app/`), and LLM-first extraction with fallbacks (`project_file_extractor/`).

## 1. Boundary detection (`app/engine/boundary_detector.py`)

```python
prompt = LLM_BOUNDARY_DETECTION_PROMPT + "\n\n" + raw_text[:10000]
manifest = await gateway.post_boundary_request(prompt)
```

- Input truncated to **10,000 chars** (documented boundary — larger dumps are
  silently un-slicable today; roadmap §3 addresses it).
- The prompt instructs: JSON array of `{filename, start_marker, end_marker}`,
  "Do not rewrite or generate code, only identify these boundaries"
  ([app/core/prompts.py](../app/core/prompts.py)).
- Gateway lifecycle: detector closes it in `finally` — one request per run.

## 2. LLM gateway (`app/core/llm_gateway.py`)

### Request
```json
POST {LLM_ENDPOINT}
Authorization: Bearer {LLM_API_KEY}
{"prompt": "<sanitized>", "max_tokens": 1500, "temperature": 0.0}
```
Temperature 0 for reproducibility; 10 s total / 5 s connect timeouts (httpx
Timeout); HTTP/2 enabled; prompt sanitized (NUL bytes stripped) before
sending.

### Reply extraction (`extract_manifest_text`)
| Response shape | Extraction |
|---|---|
| `{"response": "…"}` | Ollama `/api/generate` |
| `{"choices":[{"message":{"content":"…"}}]}` | OpenAI chat completions |
| `{"content":"…"}` | simple wrappers |
| plain string | passthrough |
| anything else | `ValueError` (unsupported shape) |

### Manifest parsing (`parse_manifest`)
1. Direct `json.loads`.
2. Strip ```` ``` ````/```` ```json ```` fences, retry.
3. Bracket-scan: first `[` → last `]`, retry.
4. Must parse to a **list**; else `ValueError`.

Then `validate_json_manifest` (schema) → manifest or hard failure.

### Error mapping
| Failure | Result |
|---|---|
| HTTP 4xx/5xx | logged with status + body excerpt; re-raised |
| unparseable reply / invalid schema | logged; `ValueError` |
| transport error | logged; re-raised |

All deterministic-engine behavior downstream is unaffected — the LLM boundary
is the only non-deterministic seam, and tests mock exactly it.

## 3. Content slicer (`app/engine/content_slicer.py`)

Pure function: `(raw_text, manifest) → {filename: content}`. Semantics in
[spec-data.md](spec-data.md) §2. Never touches the filesystem, never raises
for per-entry problems (skips + logs) — the write layer owns I/O failure
handling.

## 4. File I/O (`app/utils/file_io.py`)

- `read_input_file`: existence check → executor-threaded read → string.
- `write_output_files`: mkdir → per-file executor tasks → `gather(return_
  exceptions=True)` → per-failure logging. Partial success is possible and
  logged (documented behavior, [spec-errors.md](spec-errors.md) §4).

## 5. Extractor engine (`project_file_extractor/`)

### OllamaClient (`llm_client.py`)
- `check_connection()` → GET `/api/tags` (bool).
- `list_models()` → names from `/api/tags`.
- `generate(prompt, system_prompt=None, temperature=0.0)` → POST
  `/api/generate` `{model, prompt, stream:false, temperature}` → `response`
  text. Validates: non-empty prompt, temperature ∈ [0,1].
- Context-manager (`__enter__`/`__exit__`) closing the requests session —
  `main` uses `with OllamaClient() as client:`.

### FileExtractor (`file_extractor.py`)
- **Structure:** LLM "extract ALL file paths… one per line" → line filter
  (`^[A-Za-z0-9_\-./]+$` with a dot) → dedupe preserving order. LLM failure
  or empty ⇒ **fallback**: regex over `#{1,6} <path>` headings (path must
  contain a dot).
- **Code for one file:** LLM "output ONLY the complete code content of
  '<path>', else FILE_NOT_FOUND" → if usable, `_clean_code_response` (fence
  strip). Fallback: locate the file's heading → next heading bounds the
  section → fenced block if present, else the section text (plain listings
  supported), else None.
- Every LLM call is failure-isolated: exceptions fall through to the
  deterministic path — the tool works without a model, just less cleverly
  ([decisions.md](decisions.md) ADR-CTC-3).

### FileCreator (`file_creator.py`)
- `_safe_path`: normalize separators → reject absolute/`:`/empty → drop
  `.`/empty segments → reject `..` → resolve and require containment within
  the output root (double-check after `abspath`).
- Tracks `created_files` / `failed_files` — the CLI's summary and exit code
  derive from them.

### CLI (`main.py`)
```
validate input (exists, .txt/.md, size ≤ limit, non-empty)
→ read
→ OllamaClient: check_connection? list_models contains OLLAMA_MODEL?
→ extract structure → per-path extract code → FileCreator.write_file
→ summary; exit 0 if ≥1 file created else 1
```

## 6. Complexity

| Operation | Cost |
|---|---|
| `slice_content` (per entry) | two `str.index` scans — O(n) each, no regex |
| full app run | O(dump × entries) worst case for marker searches |
| extractor fallback | O(dump) regex pass + O(sections) fence scans |
| LLM calls (extractor) | 1 + #files (structure once, then per file) |

## 7. Extension seams

- Gateway: `format`/JSON-mode request option + retries plug into
  `post_boundary_request` ([roadmap.md](roadmap.md) §1–2).
- Slicer: pure — a `--manifest-in` mode is plumbing only
  ([roadmap.md](roadmap.md) §5).
- Extractor: new fallbacks slot into `_extract_code_fallback`'s chain.
