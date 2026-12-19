# Research Log

Sources consulted and findings applied during the documentation restoration
(2026-12-19). Format: what was researched → what was learned → where it
landed.

## R1 — Ollama structured outputs / JSON mode (authoritative)

**Sources:**
- [Ollama – Generate a response (API)](https://docs.ollama.com/api/generate)
- [Ollama – Structured Outputs capability](https://docs.ollama.com/capabilities/structured-outputs)
- [Ollama blog – Structured outputs](https://ollama.com/blog/structured-outputs)
- [Ollama GitHub – docs/api.md](https://github.com/ollama/ollama/blob/main/docs/api.md)

**Findings applied:**
- `/api/generate` accepts `format`: the string `"json"` **or a full JSON
  schema** — the model's output is then constrained, not merely requested.
- Response body of `/api/generate` is `{"response": "…"}` — confirms the
  gateway's Ollama-shape extraction and the extractor client's `.json()
  ["response"]` reading are correct for Ollama.
- Directly shaped the top roadmap item: pass the manifest JSON schema via
  `format` when the endpoint supports it, keeping the tolerant parser as
  fallback ([roadmap.md](roadmap.md) §1; design notes in
  [spec-engine.md](spec-engine.md) §2).
- Community experience (fenced-JSON failures) matches the gateway's
  three-stage tolerant parser rationale.

## R2 — LLM reply parsing robustness

**Sources:**
- Prior art in-repo (the v1.1.0 gateway fix) + the Ollama docs above.

**Findings applied:**
- Models wrap JSON in fences or prose even when told not to; robust parsing
  = direct parse → fence-strip → bracket-scan — exactly the implemented
  ladder, now documented as the contract ([spec-engine.md](spec-engine.md)
  §2, [spec-errors.md](spec-errors.md) §3).

## R3 — OSS/GDPR framing for a "data-sending" tool

**Sources:**
- [TermsFeed – Will GDPR affect open-source projects?](https://www.termsfeed.com/blog/gdpr-open-source/)
- [GDPR.eu – privacy notice guidelines](https://gdpr.eu/privacy-notice/)

**Findings applied:**
- The distinctive privacy fact for this tool is **the dump goes to the
  configured endpoint** — the policy leads with that disclosure instead of
  burying it, and separates endpoint-side data (their policy) from
  local/repo data ([privacy-policy.md](privacy-policy.md) §3).

## R4 — Async file I/O & httpx patterns

**Sources:**
- httpx timeout/`AsyncClient` semantics (in-repo usage reviewed);
  `asyncio.gather(return_exceptions=True)` partial-failure pattern (stdlib
  docs knowledge applied to the writer's behavior).

**Findings applied:**
- Per-file executor tasks + gathered exceptions = partial success with
  logging — documented as the actual contract rather than an all-or-nothing
  assumption ([spec-engine.md](spec-engine.md) §4,
  [spec-errors.md](spec-errors.md) §1).
- httpx `Timeout(10.0, connect=5.0)` recorded verbatim in
  [spec-backend.md](spec-backend.md) §4 (single-shot; retries are roadmap §2
  — `tenacity` is already a declared dependency waiting for it).

## R5 — Two-repos-in-one documentation structure

**Sources:**
- The repo's own tree (verified): `app/` (package, module-run CLI) vs
  `project_file_extractor/` (script CLI, flat imports).

**Findings applied:**
- Docs consistently name the two tools with their distinct entrypoints and
  LLM contracts ([README.md](README.md) "Two tools, one repo";
  [spec-start.md](spec-start.md) §4 table) — preventing the most likely
  reader confusion.
- Import-parity (`tests/__init__.py` packages) verified as load-bearing via
  the CI failure→fix history ([spec-ci.md](spec-ci.md) §3).

## R6 — Repo hygiene artifacts

**Sources:**
- The tree itself: root `dump.txt` (145 KB, unreferenced), declared-but-
  unimported deps (`tenacity`, `typer`, `rich`, `ollama`).

**Findings applied:**
- Both recorded honestly as maintainer decisions on the roadmap
  ([roadmap.md](roadmap.md) §6) and in the delivery/security docs (unused
  deps = supply-chain surface) — a docs pass flags, it doesn't delete.

## Accuracy checks performed during restoration

- Verified the gateway's response-shape table against the actual
  `extract_manifest_text` code before documenting it.
- Verified test counts (23 app + 20 extractor = 43) from the test files and
  the green run 50319288521.
- Verified the extractor's exit-code ladder against `main.py`'s guard order.
