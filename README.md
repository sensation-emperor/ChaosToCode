# ChaosToCode: Zero-Copy Slicer

**A Python CLI tool that uses an LLM to detect file boundaries in raw text dumps and slices the original content into structured project files without regenerating code.**

[![CI](https://github.com/sensation-emperor/ChaosToCode/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/sensation-emperor/ChaosToCode/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## Overview

When working with large raw text dumps (such as concatenated source listings or transcripts), regenerating every file through an LLM is slow and error-prone. **ChaosToCode** uses an LLM only to identify boundary markers in the input text, then slices and writes the exact substrings directly in Python.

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

- **Zero-Copy Boundary Slicing** (`app/engine/boundary_detector.py`, `app/engine/content_slicer.py`): Uses LLM-generated JSON boundary manifests to slice files directly from the source text.
- **LLM Gateway & Prompts** (`app/core/llm_gateway.py`, `app/core/prompts.py`): Configurable LLM client with retry/timeout handling (`tenacity`, `httpx`, `ollama`).
- **Path & Input Safety** (`app/utils/security.py`, `app/utils/file_io.py`): Path traversal protection and validated async file I/O.
- **Test Suite** (`tests/`, `project_file_extractor/tests/`): Pytest unit and integration tests covering the slicing engine, security helpers, LLM reply parsing, extraction, LLM client, and CLI entrypoints.

## Quickstart

### Prerequisites
- Python 3.8+
- Local [Ollama](https://ollama.com/) instance or compatible LLM endpoint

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

## Project Structure

```text
├── app/
│   ├── main.py                    # Async CLI entrypoint
│   ├── config.py                  # Environment configuration
│   ├── core/
│   │   ├── llm_gateway.py         # LLM client integration
│   │   └── prompts.py             # Boundary detection prompts
│   ├── engine/
│   │   ├── boundary_detector.py   # LLM boundary manifest generator
│   │   └── content_slicer.py      # Deterministic content slicer
│   └── utils/
│       ├── file_io.py             # Async file read/write helpers
│       ├── logger.py              # Logging configuration
│       └── security.py            # Path traversal validation
├── tests/                         # Pytest suite for the app package
├── input_data/dump.txt            # Sample raw text dump
├── project_file_extractor/        # Ollama-based extractor (own CLI + tests)
├── .env.example                   # Environment variable template
├── requirements.txt               # Python dependencies
└── LICENSE                        # MIT License
```

## License

MIT License — see [`LICENSE`](LICENSE) for details.
