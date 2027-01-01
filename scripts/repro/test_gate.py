"""Unit tests for the build-twice reproducibility gate.

Run from the repository root:

    python3 -m unittest discover -s scripts/repro -p 'test_*.py'
"""

from __future__ import annotations

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import gate


def write_files(root: Path, files: dict[str, bytes]) -> None:
    for name, data in files.items():
        path = root.joinpath(*name.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def builder(directory: Path, source: str) -> list[str]:
    path = directory / "builder.py"
    path.write_text(source, encoding="utf-8")
    return [sys.executable, str(path)]


def clean_source(names: list[str]) -> str:
    """A builder whose output is the concatenation of the declared files."""
    return f"""import pathlib
import sys
sandbox = pathlib.Path(sys.argv[-1])
names = {names!r}
parts = [(sandbox / name).read_bytes() for name in names]
(sandbox / "output").write_bytes(b"".join(parts))
(sandbox / "used-inputs").write_text("".join(name + "\\n" for name in names), encoding="utf-8")
"""


def timestamp_source(names: list[str], marker: Path) -> str:
    """On the second run, plant timestamp.txt in that sandbox and count it as an input."""
    return f"""import pathlib
import sys
sandbox = pathlib.Path(sys.argv[-1])
marker = pathlib.Path({str(marker)!r})
second = marker.exists()
marker.write_text("seen", encoding="utf-8")
if second:
    (sandbox / "timestamp.txt").write_bytes(b"2027-01-01T00:00:00Z")
names = {names!r}
used = list(names)
parts = [(sandbox / name).read_bytes() for name in names]
stamp = sandbox / "timestamp.txt"
if stamp.is_file():
    parts.append(stamp.read_bytes())
    used.append("timestamp.txt")
(sandbox / "output").write_bytes(b"".join(parts))
(sandbox / "used-inputs").write_text("".join(name + "\\n" for name in used), encoding="utf-8")
"""


def clock_source(names: list[str], marker: Path) -> str:
    """Outputs differ on the second run. used-inputs lists only the declared files."""
    return f"""import pathlib
import sys
sandbox = pathlib.Path(sys.argv[-1])
marker = pathlib.Path({str(marker)!r})
second = marker.exists()
marker.write_text("seen", encoding="utf-8")
names = {names!r}
parts = [(sandbox / name).read_bytes() for name in names]
out = b"".join(parts)
if second:
    out += b"clock"
(sandbox / "output").write_bytes(out)
(sandbox / "used-inputs").write_text("".join(name + "\\n" for name in names), encoding="utf-8")
"""


class CompareTest(unittest.TestCase):
    def test_clean_build_passes_and_names_no_fault(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            write_files(root, {"a.txt": b"alpha", "b.txt": b"beta", "sub/c.txt": b"gamma"})
            names = ["a.txt", "b.txt", "sub/c.txt"]
            command = builder(Path(tmp), clean_source(names))
            result = gate.compare(root, ["sub/c.txt", "b.txt", "a.txt"], command)
        self.assertTrue(result.passed)
        self.assertEqual(result.message, "pass")
        self.assertNotIn("fault", result.message.lower())
        self.assertNotIn("fail", result.message)
        self.assertNotIn("hidden", result.message)
        self.assertNotIn("timestamp", result.message)

    def test_injected_timestamp_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            write_files(root, {"a.txt": b"alpha"})
            command = builder(Path(tmp), timestamp_source(["a.txt"], Path(tmp) / "seen"))
            result = gate.compare(root, ["a.txt"], command)
        self.assertFalse(result.passed)
        self.assertIn("timestamp.txt", result.message)
        self.assertIn("hidden input", result.message)

    def test_hidden_clock_names_hidden_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            write_files(root, {"a.txt": b"alpha"})
            command = builder(Path(tmp), clock_source(["a.txt"], Path(tmp) / "seen"))
            result = gate.compare(root, ["a.txt"], command)
        self.assertFalse(result.passed)
        self.assertIn("hidden input", result.message)
        self.assertIn("undeclared", result.message)

    def test_builder_failure_names_builder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            write_files(root, {"a.txt": b"alpha"})
            command = builder(Path(tmp), "import sys\nsys.exit(7)\n")
            result = gate.compare(root, ["a.txt"], command)
        self.assertFalse(result.passed)
        self.assertIn("builder", result.message)

    def test_rejects_absolute_empty_and_parent_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            write_files(root, {"a.txt": b"alpha"})
            ran = Path(tmp) / "ran"
            command = builder(Path(tmp), f"import pathlib\npathlib.Path({str(ran)!r}).write_text('x')\n")
            absolute = gate.compare(root, ["/etc/passwd"], command)
            empty = gate.compare(root, [""], command)
            parent = gate.compare(root, ["../secret"], command)
        self.assertFalse(absolute.passed)
        self.assertIn("absolute", absolute.message)
        self.assertFalse(empty.passed)
        self.assertIn("empty", empty.message)
        self.assertFalse(parent.passed)
        self.assertIn("..", parent.message)
        self.assertFalse(ran.exists())

    def test_symlink_outside_root_is_not_followed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            root.mkdir()
            secret = Path(tmp) / "secret.txt"
            secret.write_bytes(b"SECRET-BYTES")
            (root / "link").symlink_to(secret)
            ran = Path(tmp) / "ran"
            command = builder(Path(tmp), f"import pathlib\npathlib.Path({str(ran)!r}).write_text('x')\n")
            result = gate.compare(root, ["link"], command)
        self.assertFalse(result.passed)
        self.assertNotIn("SECRET-BYTES", result.message)
        self.assertFalse(ran.exists())

    def test_symlink_inside_root_is_readable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            write_files(root, {"a.txt": b"hello"})
            (root / "link").symlink_to(root / "a.txt")
            command = builder(Path(tmp), clean_source(["link"]))
            result = gate.compare(root, ["link"], command)
        self.assertTrue(result.passed)
        self.assertEqual(result.message, "pass")

    def test_sandbox_holds_only_declared_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            write_files(root, {"a.txt": b"alpha", "extra.txt": b"nope"})
            source = """import pathlib
import sys
sandbox = pathlib.Path(sys.argv[-1])
if (sandbox / "extra.txt").exists():
    sys.exit(3)
(sandbox / "output").write_bytes((sandbox / "a.txt").read_bytes())
(sandbox / "used-inputs").write_text("a.txt\\n", encoding="utf-8")
"""
            result = gate.compare(root, ["a.txt"], builder(Path(tmp), source))
        self.assertTrue(result.passed)

    def test_environment_is_only_path_and_sandbox(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            write_files(root, {"a.txt": b"alpha"})
            report = Path(tmp) / "env.txt"
            source = f"""import os
import pathlib
import sys
sandbox = pathlib.Path(sys.argv[-1])
pathlib.Path({str(report)!r}).write_text(
    "\\n".join(key + "=" + value for key, value in sorted(os.environ.items())),
    encoding="utf-8",
)
(sandbox / "output").write_bytes(b"ok")
(sandbox / "used-inputs").write_text("a.txt\\n", encoding="utf-8")
"""
            os.environ["SOURCE_DATE_EPOCH"] = "0"
            try:
                result = gate.compare(root, ["a.txt"], builder(Path(tmp), source))
            finally:
                del os.environ["SOURCE_DATE_EPOCH"]
            lines = report.read_text(encoding="utf-8").splitlines()
        self.assertTrue(result.passed)
        values = dict(line.split("=", 1) for line in lines)
        # CPython may insert LC_CTYPE at startup (PEP 538). The gate does not pass it.
        self.assertLessEqual(set(values), {"GAIA_SANDBOX", "PATH", "LC_CTYPE"})
        self.assertEqual(values["PATH"], os.environ.get("PATH", ""))
        self.assertTrue(values["GAIA_SANDBOX"])
        self.assertNotIn("SOURCE_DATE_EPOCH", values)

    def test_differing_declared_input_is_named_in_sorted_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            write_files(root, {"a.txt": b"alpha", "b.txt": b"beta"})
            source = f"""import pathlib
import sys
sandbox = pathlib.Path(sys.argv[-1])
marker = pathlib.Path({str(Path(tmp) / "seen")!r})
second = marker.exists()
marker.write_text("seen", encoding="utf-8")
names = ["b.txt", "a.txt"]
parts = []
for name in names:
    path = sandbox / name
    data = path.read_bytes()
    if second:
        data = data + b"!"
        path.write_bytes(data)
    parts.append(data)
(sandbox / "output").write_bytes(b"".join(parts))
(sandbox / "used-inputs").write_text("".join(name + "\\n" for name in names), encoding="utf-8")
"""
            result = gate.compare(root, ["b.txt", "a.txt"], builder(Path(tmp), source))
        self.assertFalse(result.passed)
        self.assertEqual(result.message, "fail: a.txt")
        self.assertNotIn("hidden input", result.message)

    def test_same_output_with_an_undeclared_input_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            write_files(root, {"a.txt": b"alpha"})
            source = """import pathlib
import sys
sandbox = pathlib.Path(sys.argv[-1])
(sandbox / "notes.txt").write_bytes(b"same")
(sandbox / "output").write_bytes(b"ok")
(sandbox / "used-inputs").write_text("a.txt\\nnotes.txt\\n", encoding="utf-8")
"""
            result = gate.compare(root, ["a.txt"], builder(Path(tmp), source))
        self.assertFalse(result.passed)
        self.assertIn("hidden input", result.message)
        self.assertIn("notes.txt", result.message)


class CliTest(unittest.TestCase):
    def test_pass_exits_zero_and_fail_exits_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            write_files(root, {"a.txt": b"alpha", "b.txt": b"beta"})
            clean = builder(Path(tmp), clean_source(["a.txt", "b.txt"]))
            out = io.StringIO()
            with redirect_stdout(out):
                code = gate.main(
                    ["compare", "--root", str(root), "--input", "b.txt", "--input", "a.txt", "--", *clean]
                )
            self.assertEqual(code, 0)
            self.assertEqual(out.getvalue().strip(), "pass")

            clock = builder(Path(tmp), clock_source(["a.txt"], Path(tmp) / "seen-cli"))
            failed = io.StringIO()
            with redirect_stdout(failed):
                fail_code = gate.main(
                    ["compare", "--root", str(root), "--input", "a.txt", "--", *clock]
                )
        self.assertEqual(fail_code, 1)
        self.assertIn("hidden input", failed.getvalue())

    def test_usage_error_exits_two(self):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(gate.main(["compare", "--root", "somewhere"]), 2)
            self.assertEqual(gate.main([]), 2)


if __name__ == "__main__":
    unittest.main()
