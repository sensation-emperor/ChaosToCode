# README — ChaosToCode: Zero-Copy Slicer

**A Python CLI tool that uses an LLM to detect file boundaries in raw text
dumps and slices the original content into structured project files without
regenerating code.**

[![CI](https://github.com/sensation-emperor/ChaosToCode/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/sensation-emperor/ChaosToCode/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## Overview

When working with large raw text dumps (such as concatenated source listings
or transcripts), regenerating every file through an LLM is slow and
error-prone. **ChaosToCode** uses an LLM only to identify boundary markers in
the input text, then slices and writes the exact substrings directly in
Python.

**Status:** Implemented & verified — 43 pytest cases across two subsystems,
green on Python 3.10 & 3.12.

## Architecture

```mermaid
flowchart LR
    Input["Raw Text Dump (input_data/dump.txt)"] --> Sec["Path & Input Validation (app/utils/security.py)"]
    Sec --> IO["Async File Reader (app/utils/file_io.py)"]
    IO --> Detector["BoundaryDetector (app/engine/boundary_detector.py)"]
    Detector <--> LLM["LLMGateway (app/core/llm_gateway.py)"]
    Detector --> Manifest["JSON Boundary Manifest"]
    Manifest --> Slicer["ContentSlicer (app/engine/content_slicer.py)"]
    IO --> Slicer
    Slicer --> Out["Extracted Project Files"]
```

## Key Capabilities

- **Zero-Copy Boundary Slicing** (`app/engine/`): LLM-generated JSON boundary
  manifests drive exact substring extraction — the LLM never rewrites code.
- **Robust LLM integration** (`app/core/llm_gateway.py`): async httpx client;
  reply extraction from Ollama/OpenAI-style bodies; tolerant manifest parsing
  (fences, prose-wrapped JSON); schema validation.
- **Path & Input Safety** (`app/utils/security.py`, `app/utils/file_io.py`):
  traversal-proof path validation; relative-path-preserving output writing.
- **Ollama-based extractor** (`project_file_extractor/`): a second tool with
  its own CLI — file-structure and per-file code extraction with
  deterministic regex/fenced-block fallbacks and a traversal-safe writer.
- **Test Suite** (`tests/`, `project_file_extractor/tests/`): 43 pytest cases
  covering the slicing engine, security helpers, LLM reply parsing,
  extraction, LLM client, and CLI entrypoints.

## Two tools, one repo

| Tool | Entrypoint | LLM | Use when |
|---|---|---|---|
| **Zero-copy slicer** (`app/`) | `python -m app.main --input … --output …` | generic endpoint (`LLM_ENDPOINT`) | your dump has clear `### START/END`-style markers |
| **Project file extractor** (`project_file_extractor/`) | `python project_file_extractor/main.py <input> <output>` | local Ollama | your dump has headings + fenced code blocks |

## Quickstart

### Prerequisites
- Python 3.10+ (CI-verified floor/ceiling)
- An LLM endpoint: a generic HTTP API for `app/`, or a local
  [Ollama](https://ollama.com/) instance for the extractor

### Installation

```bash
git clone https://github.com/sensation-emperor/ChaosToCode.git
cd ChaosToCode
pip install -r requirements.txt
cp .env.example .env
```

Configure `.env` with your LLM settings, then run:

```bash
python -m app.main --input input_data/dump.txt --output output_sliced_files/
```

### CLI Options

| Flag | Default | Description |
|---|---|---|
| `--input` | `input_data/dump.txt` | Path to the raw input text file |
| `--output` | `output_sliced_files/` | Directory where sliced files are written |

### Running Tests

```bash
pytest tests/ project_file_extractor/tests/ -v
```

43 tests; the LLM is always mocked in tests — no endpoint needed
([spec-ci.md](spec-ci.md)).

## Project Structure

```text
├── app/
│   ├── main.py                    # Async CLI entrypoint
│   ├── config.py                  # Environment configuration
│   ├── core/
│   │   ├── llm_gateway.py         # LLM client: reply extraction + manifest parsing
│   │   └── prompts.py             # Boundary detection prompts
│   ├── engine/
│   │   ├── boundary_detector.py   # LLM boundary manifest generator
│   │   └── content_slicer.py      # Deterministic content slicer
│   └── utils/
│       ├── file_io.py             # Async file read/write helpers
│       ├── logger.py              # JSON logging configuration
│       └── security.py            # Path traversal validation
├── tests/                         # Pytest suite for the app package
├── input_data/dump.txt            # Sample raw text dump
├── project_file_extractor/        # Ollama-based extractor (own CLI + tests)
├── .env.example                   # Environment variable template
├── requirements.txt               # Python dependencies
└── LICENSE                        # MIT License
```

## Project Documentation

| Document | Purpose |
|---|---|
| [plan.md](plan.md) | Objectives, scope, requirements, milestones |
| [roadmap.md](roadmap.md) | Future work, in scope |
| [changelog.md](changelog.md) | Version history (Keep a Changelog) |
| [spec-engine.md](spec-engine.md) | Slicing & extraction engines |
| [spec-backend.md](spec-backend.md) | CLIs, gateway API, configuration |
| [spec-data.md](spec-data.md) | Manifest format & output layout |
| [spec-ux.md](spec-ux.md) | CLI experience |
| [spec-delivery.md](spec-delivery.md) | Packaging & release process |
| [spec-ci.md](spec-ci.md) | CI pipeline design |
| [spec-errors.md](spec-errors.md) | Error handling model |
| [spec-i18n.md](spec-i18n.md) | Localization & encoding posture |
| [spec-visual.md](spec-visual.md) | Output & presentation standards |
| [spec-start.md](spec-start.md) | Getting-started guide |
| [security.md](security.md) | Threat model (LLM + filesystem) |
| [privacy-policy.md](privacy-policy.md) | Data handling & privacy (prompts!) |
| [terms-of-service.md](terms-of-service.md) | Usage terms |
| [research-log.md](research-log.md) | Research sources & findings |
| [glossary.md](glossary.md) | Terminology |
| [decisions.md](decisions.md) | Architecture decision records |
| [commits.md](commits.md) | Commit conventions & history |
| [play-listing.md](play-listing.md) | Hands-on scenarios |

## License

MIT License — see [`LICENSE`](LICENSE) for details.
