"""CLI entrypoint for the project file extractor.

Extracts a project's file structure and code from a raw text document
using an Ollama LLM (with deterministic fallbacks) and writes the files
safely into an output directory.
"""

import sys
from pathlib import Path

from config import Config
from file_creator import FileCreator
from file_extractor import FileExtractor
from llm_client import OllamaClient

ALLOWED_EXTENSIONS = {".txt", ".md"}
MAX_FILE_SIZE_BYTES = int(Config.MAX_INPUT_FILE_SIZE_MB * 1024 * 1024)


def validate_input_file(input_path) -> bool:
    """True when *input_path* exists, has an allowed extension, is within
    the configured size limit, and is non-empty."""
    path = Path(input_path)
    if not path.is_file():
        return False
    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
        return False
    # Recompute from Config at call time so tests can adjust the limit.
    max_bytes = int(Config.MAX_INPUT_FILE_SIZE_MB * 1024 * 1024)
    if path.stat().st_size > max_bytes:
        return False
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    if not content.strip():
        return False
    return True


def read_input_file(input_path):
    """Return the document text, or None when it is whitespace-only."""
    try:
        content = Path(input_path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    if not content.strip():
        return None
    return content


def main(input_path, output_dir) -> int:
    """Run the full extraction workflow. Returns a process exit code."""
    if not validate_input_file(input_path):
        print(f"Invalid input file: {input_path}")
        return 1

    content = read_input_file(input_path)
    if content is None:
        print(f"Input file is empty: {input_path}")
        return 1

    with OllamaClient() as client:
        if not client.check_connection():
            print("Cannot reach Ollama - is 'ollama serve' running?")
            return 1

        available = client.list_models()
        if Config.OLLAMA_MODEL not in available:
            print(
                f"Model '{Config.OLLAMA_MODEL}' not available "
                f"(have: {', '.join(available) or 'none'})."
            )
            return 1

        extractor = FileExtractor(client)
        paths = extractor.extract_file_structure(content)
        if not paths:
            print("No file structure could be extracted from the document.")
            return 1

        creator = FileCreator(output_dir)
        for file_path in paths:
            code = extractor.extract_code_for_file(content, file_path)
            if code is None:
                creator.failed_files.append(file_path)
                continue
            creator.write_file(file_path, code)

    if creator.created_files:
        print(f"Created {len(creator.created_files)} file(s): "
              f"{', '.join(creator.created_files)}")
        if creator.failed_files:
            print(f"Failed to extract {len(creator.failed_files)} file(s): "
                  f"{', '.join(creator.failed_files)}")
        return 0

    print("Extraction failed: no files could be written.")
    return 1


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Project File Extractor")
    parser.add_argument("input", help="Path to the raw project document")
    parser.add_argument("output", help="Directory for the extracted files")
    args = parser.parse_args()
    sys.exit(main(args.input, args.output))
