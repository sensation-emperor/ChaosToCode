"""Integration test: manifest -> slicer -> on-disk files, end to end.

The LLM boundary-detection step is mocked (no network); everything after
it is the real code path: ContentSlicer + write_output_files.
"""

import asyncio
import os

from app.engine.content_slicer import ContentSlicer
from app.utils.file_io import write_output_files

RAW = """preamble

### START module1.py
def hello():
    print("Hello World")
### END module1.py

random text

### START src/nested/util.py
def util():
    return 42
### END src/nested/util.py
"""

MANIFEST = [
    {
        "filename": "module1.py",
        "start_marker": "### START module1.py",
        "end_marker": "### END module1.py",
    },
    {
        "filename": "src/nested/util.py",
        "start_marker": "### START src/nested/util.py",
        "end_marker": "### END src/nested/util.py",
    },
]


def test_manifest_to_files_end_to_end(tmp_path):
    files = ContentSlicer().slice_content(RAW, MANIFEST)
    assert set(files) == {"module1.py", "src/nested/util.py"}

    out_dir = str(tmp_path / "output_sliced_files")
    asyncio.run(write_output_files(files, out_dir))

    assert os.path.exists(os.path.join(out_dir, "module1.py"))
    module1 = open(os.path.join(out_dir, "module1.py"), encoding="utf-8").read()
    assert 'print("Hello World")' in module1

    util_path = os.path.join(out_dir, "src", "nested", "util.py")
    assert os.path.exists(util_path)
    assert "return 42" in open(util_path, encoding="utf-8").read()


def test_traversal_filenames_are_rejected(tmp_path):
    files = {"../../evil.py": "malicious", "ok.py": "fine"}
    out_dir = str(tmp_path / "out")

    asyncio.run(write_output_files(files, out_dir))

    assert os.path.exists(os.path.join(out_dir, "ok.py"))
    # Nothing may be written outside the output directory.
    assert not os.path.exists(str(tmp_path / "evil.py"))


def test_sample_input_data_dump(tmp_path):
    """Slice the repo's own sample dump with its canonical markers."""
    dump_path = os.path.join(
        os.path.dirname(__file__), "..", "input_data", "dump.txt"
    )
    with open(dump_path, encoding="utf-8") as fh:
        raw = fh.read()

    manifest = [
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
    files = ContentSlicer().slice_content(raw, manifest)
    asyncio.run(write_output_files(files, str(tmp_path / "out")))

    assert os.path.exists(str(tmp_path / "out" / "module1.py"))
    assert os.path.exists(str(tmp_path / "out" / "module2.py"))
