# Spec — Backend Services & APIs (spec-backend)

CLIs, the gateway API surface, configuration, and environment contracts.

## 1. Processes

| Tool | Invocation | Needs |
|---|---|---|
| Zero-copy slicer | `python -m app.main --input <dump> --output <dir>` | `LLM_ENDPOINT` + `LLM_API_KEY` (or whatever the endpoint accepts) |
| Extractor | `python project_file_extractor/main.py <input> <output>` | local Ollama (`OLLAMA_HOST`, model pulled) |
| Tests | `pytest tests/ project_file_extractor/tests/ -v` | nothing (LLMs mocked) |

Both are plain stdlib+deps CLI processes — no daemons, no servers.

## 2. CLI — `app.main`

| Flag | Default | Meaning |
|---|---|---|
| `--input` | `input_data/dump.txt` | raw dump path |
| `--output` | `output_sliced_files/` | output directory (created) |

Exit codes: `0` success · `1` any fatal error (invalid path, LLM failure,
manifest rejection) — logged with `exc_info` on the way out.

Flow: validate paths (`validate_path_safely`) → read dump → detect
boundaries (LLM) → slice → write files. Per-entry marker misses are logged
and skipped; everything else fatal.

## 3. CLI — `project_file_extractor.main`

```
python project_file_extractor/main.py <input> <output>
```

Positional `input`, `output`. Guards in order, each exiting 1 with a message:
1. `validate_input_file` — exists, extension ∈ {.txt, .md}, size ≤
   `MAX_INPUT_FILE_SIZE_MB` (recomputed at call time so tests can shrink it),
   non-empty content.
2. Ollama reachable (`check_connection`).
3. Configured model present in `list_models()`.
4. Structure extraction non-empty.

Summary line: `Created N file(s): …` (+ failed list if any) → exit 0;
otherwise `Extraction failed: no files could be written.` → exit 1.

## 4. Gateway API surface (library)

```python
gw = LLMGateway(endpoint=…, api_key=…)     # defaults from settings
manifest = await gw.post_boundary_request(prompt)   # validated list
await gw.close()
```

- Returns a **validated** manifest (list of dicts with the three keys).
- Raises on: HTTP errors, unsupported response shapes, unparseable/nonschema
  manifests — caller decides (the CLI exits; library users retry).
- Helpers exported for testing: `extract_manifest_text(data) -> str`,
  `parse_manifest(text) -> list` ([spec-engine.md](spec-engine.md) §2).

## 5. Extractor API surface (library)

```python
with OllamaClient(base_url=None, model=None, timeout=None) as client:
    client.check_connection() -> bool
    client.list_models() -> [str]
    client.generate(prompt, system_prompt=None, temperature=0.0) -> str

ext = FileExtractor(client)          # client optional → fallbacks only
ext.extract_file_structure(content) -> [str]
ext.extract_code_for_file(content, path) -> str | None

fc = FileCreator(output_dir)
fc.write_file(path, content) -> bool   # tracks created_files/failed_files
```

ValueError contracts: empty prompt; temperature outside [0,1]
([spec-errors.md](spec-errors.md) §2).

## 6. Configuration

### `app/config.py` (`settings`)
| Key | Env | Default |
|---|---|---|
| `LLM_API_KEY` | `LLM_API_KEY` | `""` |
| `LLM_ENDPOINT` | `LLM_ENDPOINT` | `https://llm.api/endpoint` (placeholder — must be set) |

### `project_file_extractor/config.py` (`Config`)
| Key | Env | Default |
|---|---|---|
| `OLLAMA_HOST` | `OLLAMA_HOST` | `http://localhost:11434` |
| `OLLAMA_MODEL` | `OLLAMA_MODEL` | `qwen2.5:32b` |
| `OLLAMA_TIMEOUT` | `OLLAMA_TIMEOUT` | `120` (seconds) |
| `MAX_INPUT_FILE_SIZE_MB` | `MAX_INPUT_FILE_SIZE_MB` | `50` |

Both load `.env` via python-dotenv; `.env.example` documents the slicer's
keys. Secrets live only in the environment — never logged (the logger's
messages carry status/body excerpts of *responses*, and the auth header is
never stringified into logs; [security.md](security.md) §6).

## 7. API request/response contract with the LLM endpoint

Request (slicer):
```json
{"prompt": "<sanitized prompt + dump[:10000]>", "max_tokens": 1500, "temperature": 0.0}
```
Accepted response bodies: Ollama-generate, OpenAI-chat, `{"content"}`, raw
string — full table in [spec-engine.md](spec-engine.md) §2. Endpoints that
support native JSON mode can be adopted without touching the parser
([roadmap.md](roadmap.md) §1).

## 8. Observability

- **Logging:** JSON lines to stdout — `{"timestamp", "level", "module",
  "message"}`; per-module named loggers; handler added once per logger.
- Events worth grepping: "Obtained JSON manifest…", "Sliced N files…",
  "Rejected unsafe output filename", "Marker not found…", "LLM HTTP error".
- No metrics/tracing (out of scope); logs are the operational surface.
