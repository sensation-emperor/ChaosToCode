"""Safe project-file writer: refuses to write outside the output root."""

import os


class FileCreator:
    """Writes extracted files into an output directory, safely."""

    def __init__(self, output_dir: str):
        self.output_dir = os.path.abspath(output_dir)
        self.created_files = []
        self.failed_files = []

    def write_file(self, file_path: str, content: str) -> bool:
        """Write *content* to *file_path* inside the output root.

        Relative paths (including subdirectories) are supported; path
        traversal and absolute paths are refused.
        """
        safe_path = self._safe_path(file_path)
        if safe_path is None:
            self.failed_files.append(file_path)
            return False

        try:
            parent = os.path.dirname(safe_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(safe_path, "w", encoding="utf-8") as fh:
                fh.write(content)
            self.created_files.append(file_path)
            return True
        except OSError:
            self.failed_files.append(file_path)
            return False

    def _safe_path(self, file_path: str):
        if not file_path or not isinstance(file_path, str):
            return None
        normalized = file_path.replace("\\", "/")
        if (
            normalized.startswith("/")
            or ":" in normalized
            or os.path.isabs(normalized)
        ):
            return None
        parts = [p for p in normalized.split("/") if p not in ("", ".")]
        if not parts or any(p == ".." for p in parts):
            return None
        resolved = os.path.abspath(os.path.join(self.output_dir, *parts))
        if not resolved.startswith(os.path.abspath(self.output_dir) + os.sep):
            return None
        return resolved
