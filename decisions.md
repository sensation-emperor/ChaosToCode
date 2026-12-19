# Decisions (Architecture Decision Records)

Significant decisions with lasting consequences, newest last. Format:
context → decision → consequences → status. Verified against the code and CI
history before recording.

---

## ADR-CTC-1: Zero-copy slicing — the LLM never generates file content

- **Status:** Accepted (initial design; the project's founding decision)
- **Context:** Regenerating files via an LLM is slow, costly, and
  hallucination-prone; the model only needs to find *where* files begin and
  end.
- **Decision:** The LLM's sole output is a boundary manifest; a deterministic
  Python engine extracts exact substrings.
- **Consequences:** (+) Extracted code is byte-identical to the source — no
  hallucinated APIs, no license drift; cheap (one call, ~1500 tokens);
  testable without an LLM. (−) Quality depends on marker discipline in the
  dump; dumps without markers need the extractor's heading/fence approach
  instead.
- **Related:** [plan.md](plan.md) §1; [spec-engine.md](spec-engine.md) §3.

## ADR-CTC-2: Two-tier failure semantics — fatal contract vs skipped entries

- **Status:** Accepted (v1.1.0, formalized)
- **Context:** A manifest is a batch: some entries may be fine while others
  reference markers that don't exist or paths that are unsafe.
- **Decision:** Contract-level failures (HTTP, unparseable reply, schema-
  invalid manifest) abort the run; entry-level failures (missing fields,
  marker not found, unsafe filename) log and skip.
- **Consequences:** (+) One poisoned entry can't destroy a useful extraction;
  the summary/log tells the operator exactly what was skipped and why.
  (−) Partial success is possible — surfaced honestly in output and exit
  codes (exit 0 with a "skipped" trail), documented in
  [spec-errors.md](spec-errors.md) §1/§3.
- **Related:** [spec-data.md](spec-data.md) §2.

## ADR-CTC-3: Deterministic fallbacks in the extractor (LLM is optional)

- **Status:** Accepted (v1.1.0, implementing the committed tests' contracts)
- **Context:** The extractor's tests demand extraction works when the LLM
  fails or answers unusably.
- **Decision:** Every LLM call is failure-isolated: structure extraction
  falls back to heading regex; per-file code falls back to fenced-block or
  raw-section extraction; `FileExtractor(client=None)` runs fallbacks only.
- **Consequences:** (+) The tool works with no model (dumber but functional);
  degraded-mode behavior is testable. (−) Fallback extraction is cruder than
  LLM extraction (heading discipline required in the dump).
- **Related:** [spec-engine.md](spec-engine.md) §5.

## ADR-CTC-4: English-only, no i18n framework

- **Status:** Accepted (2026-12-19, documentation pass)
- **Context:** Two CLIs with a few dozen English messages, some asserted by
  tests.
- **Decision:** English-only; contributor rules keep future extraction cheap
  ([spec-i18n.md](spec-i18n.md) §5).
- **Consequences:** (+) No framework; tests stay the string contract. (−)
  Localization later is a MINOR-release change.
- **Related:** org-wide posture (same decision in PFT's docs).

## ADR-CTC-5: Packaging metadata + release tagging (PROPOSED)

- **Status:** Proposed (2026-12-19, documentation pass)
- **Context:** No `pyproject.toml` (despite package-style `app/`) and no git
  tags/releases; [changelog.md](changelog.md) compare links don't resolve.
- **Proposal:** Add `pyproject.toml` with two console scripts
  (`chaostocode = app.main:main`, `project-file-extractor =
  project_file_extractor.main:main`), tag the current state `v1.1.0`, publish
  a GitHub release per the checklist ([spec-delivery.md](spec-delivery.md)
  §5).
- **Consequences:** (+) Addressable versions; installable CLI; compare links
  work. (−) Naming/ownership decisions (PyPI or not) belong to the owner.
- **Decision needed from:** repo owner. No action taken in this docs pass.

## ADR-CTC-6: Import-parity packages as the CI fix (structural, not flags)

- **Status:** Accepted (v1.1.0 — after two red runs diagnosed to path
  semantics)
- **Context:** Plain `pytest` didn't resolve `app` (repo-root) or
  `file_extractor` (subdir) imports; only `python -m pytest` did.
- **Decision:** `tests/__init__.py` and
  `project_file_extractor/tests/__init__.py` — making test dirs packages so
  pytest inserts the right roots on `sys.path`. No `pythonpath` ini hacks.
- **Consequences:** (+) Both invocation styles work everywhere (verified
  locally before the fix push); zero configuration. (−) Two tiny files whose
  purpose isn't obvious — hence the comments in them and this ADR.
- **Related:** [spec-ci.md](spec-ci.md) §3.
