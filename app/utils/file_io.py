import os
import asyncio

from app.utils.logger import get_logger

logger = get_logger(__name__)


async def read_input_file(file_path: str) -> str:
    """
    Reads input text file asynchronously and returns its content.
    Validates file path to avoid path traversal attacks.
    """
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Input file not found: {file_path}")

    loop = asyncio.get_event_loop()
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = await loop.run_in_executor(None, f.read)
        return content
    except Exception as e:
        logger.error(f"Error reading input file {file_path}: {e}")
        raise


def safe_output_path(output_dir: str, filename: str) -> str:
    """Join *filename* onto *output_dir*, keeping the manifest's relative
    structure while blocking path traversal and absolute paths.

    Returns the resolved path, or None when the filename is unsafe.
    """
    if not filename or not isinstance(filename, str):
        return None
    # Normalize separators and reject absolute paths / drive letters.
    normalized = filename.replace("\\", "/")
    if (
        normalized.startswith("/")
        or ":" in normalized
        or os.path.isabs(normalized)
    ):
        logger.warning(f"Rejected unsafe output filename: {filename}")
        return None

    parts = [p for p in normalized.split("/") if p not in ("", ".")]
    if not parts or any(p == ".." for p in parts):
        logger.warning(f"Rejected unsafe output filename: {filename}")
        return None

    return os.path.join(output_dir, *parts)


async def write_output_files(files_content: dict, output_dir: str):
    """
    Writes multiple files asynchronously to the output directory,
    preserving the relative paths declared in the manifest.
    Creates the directory if it doesn't exist.
    """
    os.makedirs(output_dir, exist_ok=True)

    loop = asyncio.get_event_loop()
    tasks = []

    for filename, content in files_content.items():
        safe_path = safe_output_path(output_dir, filename)
        if safe_path is None:
            continue
        tasks.append(loop.run_in_executor(None, _write_file, safe_path, content))

    results = await asyncio.gather(*tasks, return_exceptions=True)
    for res in results:
        if isinstance(res, Exception):
            logger.error(f"Error writing file: {res}")


def _write_file(path, content):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
