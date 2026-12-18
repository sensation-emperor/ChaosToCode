"""Extract file structure and per-file code from a raw project document.

LLM-first with a deterministic regex fallback, so the tool still works
when the model is unavailable or returns unusable answers.
"""

import re

from llm_client import OllamaClient

# A file heading line like "## src/main.py" or "# requirements.txt"
_HEADING_RE = re.compile(r"^\s*#{1,6}\s+(?P<path>[A-Za-z0-9_\-./]+)\s*$", re.M)
# A fenced code block
_FENCE_RE = re.compile(r"```[A-Za-z0-9_+-]*\n(?P<body>.*?)```", re.S)


class FileExtractor:
    """Combines LLM extraction with regex fallbacks on the raw document."""

    def __init__(self, llm_client: OllamaClient = None):
        self.llm = llm_client

    # ------------------------------------------------------------------
    # File structure
    # ------------------------------------------------------------------

    def extract_file_structure(self, content: str) -> list:
        """Return every file path declared in the document (LLM first,
        heading regex fallback)."""
        paths = []
        if self.llm is not None:
            try:
                reply = self.llm.generate(
                    "Extract ALL file paths from the following project "
                    "document. Reply with one path per line and nothing "
                    "else.\n\n" + content
                )
                for line in reply.splitlines():
                    candidate = line.strip().strip("`")
                    if candidate and "/" in candidate or "." in candidate:
                        if re.match(r"^[A-Za-z0-9_\-./]+$", candidate):
                            paths.append(candidate)
            except Exception:
                paths = []

        if not paths:
            paths = [
                m.group("path")
                for m in _HEADING_RE.finditer(content)
                if "." in m.group("path")
            ]

        # Deduplicate, preserving order.
        seen = set()
        unique = []
        for path in paths:
            if path not in seen:
                seen.add(path)
                unique.append(path)
        return unique

    # ------------------------------------------------------------------
    # Code extraction
    # ------------------------------------------------------------------

    def extract_code_for_file(self, content: str, file_path: str):
        """Return the code for *file_path* (LLM first, fenced-block
        fallback). Returns None when nothing can be found."""
        if self.llm is not None:
            try:
                reply = self.llm.generate(
                    f"From the following project document, output ONLY the "
                    f"complete code content of the file '{file_path}'. "
                    f"If it is not present reply exactly FILE_NOT_FOUND."
                    f"\n\n{content}"
                )
                if reply and reply.strip() != "FILE_NOT_FOUND":
                    return self._clean_code_response(reply)
            except Exception:
                pass

        return self._extract_code_fallback(content, file_path)

    def _extract_code_fallback(self, content: str, file_path: str):
        """Find the heading for *file_path* and return its code.

        Prefers a fenced code block inside the section; when the section
        has no fence, the remaining section text is treated as the code
        (e.g. plain concatenated listings). Returns None when the file
        has no heading or the section is empty.
        """
        matches = list(_HEADING_RE.finditer(content))
        for index, match in enumerate(matches):
            if match.group("path") != file_path:
                continue
            section_start = match.end()
            section_end = matches[index + 1].start() if index + 1 < len(matches) else len(content)
            section = content[section_start:section_end]

            fence = _FENCE_RE.search(section)
            if fence:
                return self._clean_code_response(fence.group("body"))

            text = section.strip()
            return text if text else None
        return None

    @staticmethod
    def _clean_code_response(code: str) -> str:
        """Strip markdown fences and surrounding whitespace from a reply."""
        if code is None:
            return None
        text = code.strip()
        if text.startswith("```"):
            lines = text.splitlines()
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip().endswith("```"):
                lines = lines[:-1]
            text = "\n".join(lines).strip()
        return text
