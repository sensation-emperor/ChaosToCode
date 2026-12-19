# Terms of Service

**Effective date:** 2026-12-19 · **Project:** ChaosToCode: Zero-Copy Slicer ·
**Maintainer:** sensation-emperor (UnnatSystems Labs)

These terms govern use of the ChaosToCode **source code, documentation, and
repository services** (issues, PRs, CI). By cloning, running, or contributing,
you agree to them. The code is MIT-licensed ([LICENSE](LICENSE)); these terms
add repository-usage expectations and do not narrow the license.

## 1. License grant

MIT: use, copy, modify, merge, publish, distribute, sublicense, and sell —
with the copyright/permission notice retained. Personal and commercial use
both permitted.

## 2. What this software is (and is not)

An **LLM-assisted text-slicing utility**: the model identifies boundaries; a
deterministic engine extracts exactly those substrings. It is not: a code
generator, a security boundary, or a validator of file contents. Two
consequences are part of the product: (a) your dump is transmitted to the
LLM endpoint you configure ([privacy-policy.md](privacy-policy.md) §3), and
(b) the model can produce bad manifests — the tool's defenses (validation,
path fences, skip-and-continue) limit the blast radius but do not guarantee
extraction quality.

## 3. Acceptable use

For repository services (issues, PRs, Actions):

- Be civil; no harassment, hate, or abuse ([GitHub Community Guidelines](https://docs.github.com/en/site-policy/github-terms/github-community-guidelines) as baseline).
- No spam, advertising, or off-topic flooding; no malicious payloads; no CI
  abuse (mining, fuzz-DoS).
- **Do not attach real proprietary/private dumps** to issues or PRs —
  sanitize first (the repository is public).
- Prompt-injection experiments belong in your own forks/instances, not in
  reports aimed at burning CI or harassing maintainers.

The maintainer may remove content or restrict repository features for
violations.

## 4. Contributions

- Welcome within the documented scope ([plan.md](plan.md) §2) — the no-code-
  generation boundary is the load-bearing one; check
  [roadmap.md](roadmap.md) and [decisions.md](decisions.md) first.
- Contributions are licensed back under MIT (standard PR licensing).
- You confirm you have the rights to submit what you submit.
- Conventions: [commits.md](commits.md); gateway/LLM behavior changes need
  tests at the parsing seam in the same change; architectural proposals go
  through an ADR entry.

## 5. Warranty and liability

Per the MIT license: provided **"AS IS", WITHOUT WARRANTY OF ANY KIND**; the
authors are **not liable** for any claim or damages. For this tool that
concretely includes: **whatever your configured LLM endpoint does with your
dump**, incorrect/incomplete extraction from adversarial or malformed dumps,
and any consequences of files written per a manifest you approved. The
path fences and validation reduce accidents; they are not a guarantee
([security.md](security.md) §4).

## 6. Availability

Best-effort, zero-SLA personal project. Tags/releases per
[spec-delivery.md](spec-delivery.md) §5 (proposed to start —
[decisions.md](decisions.md) ADR-CTC-5); support via issues when the
maintainer has bandwidth.

## 7. Third-party services

- **GitHub** hosts the project under [GitHub's Terms](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service).
- **Your LLM endpoint / Ollama instance** — operated by you; their terms and
  policies govern data you send there ([privacy-policy.md](privacy-policy.md) §3).
- The software contacts nothing else (no CDNs, no telemetry).

## 8. Changes to these terms

Changes land as commits to this file with a new effective date and a
[changelog.md](changelog.md) note. Continued use of repository services after
a change constitutes acceptance; downloaded code remains under the license
(and these terms as of your download).

## 9. Contact

Open an issue at https://github.com/sensation-emperor/ChaosToCode/issues.
