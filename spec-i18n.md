# Spec — i18n (spec-i18n)

Internationalization, encoding, and localization posture.

## 1. Current state (and why)

- **UI language:** English only — CLI messages, log strings, prompts.
- **No i18n framework** — no gettext/Babel; the strings live in code and are
  behavior-adjacent (some asserted in tests). Wiring i18n would touch every
  message for no current user value — recorded posture, same as the org's
  other repos ([decisions.md](decisions.md) ADR-CTC-4).

## 2. What is already locale/encoding-safe

| Aspect | State |
|---|---|
| File I/O | UTF-8 explicit in every `open()` (read and write) — no default-codepage drift on Windows |
| Markers/filenames | compared as decoded strings; Python string ops are locale-independent |
| Output paths | preserved as given (relative, `/`-separated); no locale-dependent path munging |
| Sorting | extractor dedupe preserves first-seen order — no collation dependency |
| JSON | stdlib `json` — UTF-8 by convention, ASCII-escaped output is still valid JSON |
| Logs | JSON-lines with `%s`-style interpolation; user data (filenames) passes through unmodified |
| No locale API calls | no `locale.*`, no `str(time)` formatting anywhere |

Deliberate constraint worth naming: `validate_path_safely` (app) and the
extractor's path filters accept only `[A-Za-z0-9_\-./]`-style paths — a
**project-scoped rule** for its own inputs, which also keeps manifests and
output paths locale-independent. Non-ASCII *content* inside dumps is
unaffected (content is copied verbatim; only paths/markers are constrained).

## 3. LLM-specific i18n considerations

| Aspect | Posture |
|---|---|
| Prompt language | English — boundary-detection instructions; models respond in the requested JSON regardless of dump language (the dump is appended as *data*, not instructions) |
| Prompt-injection surface | the dump is user data appended to the prompt; the blast radius is limited to boundary quality (the engine never executes model instructions) — analyzed in [security.md](security.md) §4 |
| Non-English dumps | work: markers are matched verbatim, so a Chinese dump with `### START main.py` markers slices identically; filenames remain as the manifest declares them |
| Sanitization | strips NUL bytes only — content bytes pass through |

## 4. Boundaries (documented, accepted)

- Log/console strings are English; operators in other locales read English.
- `.env.example` comments are English.
- No RTL/Unicode-normalization handling in paths — a manifest with
  `café.py` (NFC vs NFD) would create whichever byte sequence it declares;
  acceptable for a dev tool, documented here so it isn't mistaken for a bug.

## 5. Rules for contributors

1. Whole-literal user-facing strings with `%s`/f-string placeholders — no
   concatenation-built sentences.
2. Keep every `open()` with explicit `encoding="utf-8"`.
3. Never add locale-dependent formatting to CLI output.
4. New log messages follow the JSON formatter ([spec-visual.md](spec-visual.md) §3);
   wording changes ride with asserting tests ([commits.md](commits.md) §4).

## 6. Revisit triggers

Open an ADR before localizing if: the CLIs grow interactive UX; a second
language is actually needed; or the tool is embedded in a localized product.
Estimated shape: gettext over the two CLI modules with message IDs = current
English strings ([spec-delivery.md](spec-delivery.md) §6 versioning applies).
