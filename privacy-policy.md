# Privacy Policy

**Effective date:** 2026-12-19 · **Project:** ChaosToCode: Zero-Copy Slicer
· **Maintainer:** sensation-emperor (UnnatSystems Labs)

## 1. Scope

This policy covers the ChaosToCode **software** (source, docs, CI) and its
**repository** on GitHub. The software is self-hosted: whoever runs it
operates it — and *what you run it against* is the central privacy question
for this tool.

## 2. The short version

The software itself has **no telemetry, analytics, accounts, or outbound
calls** beyond the one you configure: the slicer sends your dump (up to its
first 10,000 characters) **to the LLM endpoint you set**; the extractor sends
prompts (and, for per-file extraction, sections of your dump) **to your local
Ollama**. Nothing else leaves your machine, and nothing is stored beyond the
files you asked for.

## 3. Data the software processes — and where it goes

| Data | Processed | Destination |
|---|---|---|
| Your dump text (first 10k chars) | slicer | **the LLM endpoint you configured** — this is the product |
| Per-file prompts containing dump sections | extractor | **your local Ollama** |
| Boundary manifests (filenames + markers) | both | processed locally; optionally printed in logs |
| Extracted file contents | both | written to **your output directory** — never sent anywhere |
| Filenames/paths | both | local logs; rejected paths included |

**This is the disclosure that matters:** using the slicer means sharing your
dump's beginning with whatever endpoint `LLM_ENDPOINT` points at. If that's
a third-party cloud API, your code is their data under *their* policy. With
a local Ollama endpoint, nothing leaves your machine. Choose accordingly —
don't point the slicer at secrets you wouldn't paste into that provider's
console ([security.md](security.md) §2).

## 4. Data the software does NOT process

- No accounts, credentials, or identity fields.
- No IP/UA/logging of network peers; server logs are local JSON lines about
  the run, never content.
- No persistence: no databases, no caches — output files and logs only.
- No third-party calls from the *client page* (there is none) or from CI.

## 5. Data the project's infrastructure processes (GitHub)

Repository interactions are governed by [GitHub's Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-privacy-statement).
CI checks out public source, installs public packages, and runs tests with
**mocked LLMs** — it never contacts any endpoint and uses no secrets
(`permissions: contents: read`). The stray root `dump.txt` (145 KB) is part
of the public repository — if it contains anything sensitive, that's a
maintainer action item already flagged on the roadmap
([roadmap.md](roadmap.md) §6).

## 6. Your rights

- **App data:** you are the controller and processor. Everything is inspectable
  (output dir, logs) and erasable (delete the output dir and `.env`).
- **Endpoint-side data:** governed by that endpoint's operator/policy — the
  docs deliberately surface this so the choice is informed.
- **Repository data:** for personal data in commits/issues you authored,
  open an issue and the maintainer will assist via GitHub's processes.
- The project performs no processing of personal data on behalf of its users
  ([research-log.md](research-log.md) R3 records the OSS-GDPR analysis).

## 7. Children

General-audience developer tool; no personal data is collected from anyone
by the project itself.

## 8. Changes

Material changes land as commits to this file with a new effective date and
a [changelog.md](changelog.md) note. Any feature that adds storage,
telemetry, or new network destinations (e.g. the persistence-adjacent ideas
in [decisions.md](decisions.md)) would require a plan revision, an ADR, and
a fresh review of this policy first.

## 9. Contact

Open an issue at https://github.com/sensation-emperor/ChaosToCode/issues.
