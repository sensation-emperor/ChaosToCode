"""Unit tests for the ContentSlicer engine."""

import pytest

from app.engine.content_slicer import ContentSlicer

RAW = """preamble line

### START module1.py
def hello():
    print("Hello World")
### END module1.py

Some random text.

### START module2.py
class Foo:
    pass
### END module2.py

tail text
"""

MANIFEST = [
    {
        "filename": "module1.py",
        "start_marker": "### START module1.py",
        "end_marker": "### END module1.py",
    },
    {
        "filename": "module2.py",
        "start_marker": "### START module2.py",
        "end_marker": "### END module2.py",
    },
]


def test_slices_all_files_between_markers():
    slicer = ContentSlicer()
    result = slicer.slice_content(RAW, MANIFEST)

    assert set(result) == {"module1.py", "module2.py"}
    assert result["module1.py"] == 'def hello():\n    print("Hello World")'
    assert result["module2.py"] == "class Foo:\n    pass"


def test_missing_marker_is_skipped_not_fatal():
    slicer = ContentSlicer()
    broken = [{"filename": "ghost.py", "start_marker": "### START nope", "end_marker": "### END nope"}]
    result = slicer.slice_content(RAW, broken)
    assert result == {}


def test_entry_missing_required_fields_is_skipped():
    slicer = ContentSlicer()
    result = slicer.slice_content(RAW, [{"filename": "x.py", "start_marker": "a"}])
    assert result == {}


def test_empty_manifest_returns_empty_dict():
    slicer = ContentSlicer()
    assert slicer.slice_content(RAW, []) == {}


def test_nested_relative_paths_are_preserved():
    slicer = ContentSlicer()
    manifest = [
        {
            "filename": "src/utils/helper.py",
            "start_marker": "### START module1.py",
            "end_marker": "### END module1.py",
        }
    ]
    result = slicer.slice_content(RAW, manifest)
    assert set(result) == {"src/utils/helper.py"}


def test_first_marker_occurrence_wins():
    """A marker appearing twice: slicing uses the first occurrence."""
    text = "### START a.py\none\n### END a.py\n### START a.py\ntwo\n### END a.py"
    manifest = [
        {"filename": "a.py", "start_marker": "### START a.py", "end_marker": "### END a.py"}
    ]
    result = ContentSlicer().slice_content(text, manifest)
    assert result["a.py"] == "one"
