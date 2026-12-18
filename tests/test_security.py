"""Unit tests for security helpers and LLM reply parsing."""

import pytest

from app.utils.security import (
    sanitize_text_input,
    validate_json_manifest,
    validate_path_safely,
)
from app.core.llm_gateway import extract_manifest_text, parse_manifest


# ---------------------------------------------------------------------------
# validate_path_safely
# ---------------------------------------------------------------------------

def test_valid_relative_paths():
    assert validate_path_safely("input_data/dump.txt") is True
    assert validate_path_safely("output_sliced_files") is True
    assert validate_path_safely("app/main.py") is True


def test_rejects_traversal_and_absolute_paths():
    assert validate_path_safely("../secrets") is False
    assert validate_path_safely("/etc/passwd") is False
    assert validate_path_safely("~/.ssh") is False


def test_rejects_spaces_and_special_characters():
    assert validate_path_safely("my file.txt") is False
    assert validate_path_safely("C:\\temp\\x") is False


# ---------------------------------------------------------------------------
# sanitize_text_input / validate_json_manifest
# ---------------------------------------------------------------------------

def test_sanitize_strips_null_bytes():
    assert sanitize_text_input("ab\x00cd") == "abcd"


def test_manifest_validation_accepts_valid_entries():
    manifest = [
        {"filename": "a.py", "start_marker": "### START a.py", "end_marker": "### END a.py"},
        {"filename": "b.py", "start_marker": "### START b.py", "end_marker": "### END b.py"},
    ]
    assert validate_json_manifest(manifest) is True


def test_manifest_validation_rejects_bad_structures():
    assert validate_json_manifest("not a list") is False
    assert validate_json_manifest([{"filename": "a", "start_marker": "s"}]) is False
    assert validate_json_manifest(["entry"]) is False
    assert validate_json_manifest(
        [{"filename": "", "start_marker": "s", "end_marker": "e"}]
    ) is False


# ---------------------------------------------------------------------------
# extract_manifest_text (LLM response shapes)
# ---------------------------------------------------------------------------

def test_extract_ollama_style_response():
    assert extract_manifest_text({"response": "[]"}) == "[]"


def test_extract_openai_chat_style_response():
    data = {"choices": [{"message": {"content": "[1]"}}]}
    assert extract_manifest_text(data) == "[1]"


def test_extract_plain_content_and_string():
    assert extract_manifest_text({"content": "x"}) == "x"
    assert extract_manifest_text("raw") == "raw"


def test_extract_unsupported_shape_raises():
    with pytest.raises(ValueError):
        extract_manifest_text({"unexpected": 1})


# ---------------------------------------------------------------------------
# parse_manifest (JSON extraction from model replies)
# ---------------------------------------------------------------------------

def test_parse_plain_json_array():
    assert parse_manifest('[{"filename": "a.py"}]') == [{"filename": "a.py"}]


def test_parse_markdown_fenced_json():
    text = "```json\n[{\"filename\": \"a.py\"}]\n```"
    assert parse_manifest(text) == [{"filename": "a.py"}]


def test_parse_json_embedded_in_prose():
    text = 'Here is the manifest you asked for:\n[{"filename": "a.py"}]\nThanks!'
    assert parse_manifest(text) == [{"filename": "a.py"}]


def test_parse_rejects_non_array_and_garbage():
    with pytest.raises(ValueError):
        parse_manifest('{"filename": "a.py"}')  # object, not array
    with pytest.raises(ValueError):
        parse_manifest("no json here at all")
