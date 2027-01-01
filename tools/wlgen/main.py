"""Write or check the generated Wayland client bindings (TASK-007).

    python3 tools/wlgen/main.py           write the bindings
    python3 tools/wlgen/main.py --check   fail when the bindings differ from the XML

The check reads the vendored XML and compares it with the generated files. It does not open a display.
"""

from __future__ import annotations

import pathlib
import sys

from build import assemble
from emit import MARKER

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = ROOT / "crates" / "theia" / "spec"
OUT = ROOT / "crates" / "theia"
BANNER = "// " + MARKER


def generated_on_disk(out: pathlib.Path) -> dict[str, str]:
    """Generated .blood files in the package root, keyed by file name."""
    found = {}
    for path in sorted(out.glob("*.blood")):
        text = path.read_text(encoding="utf-8")
        if text.startswith(BANNER):
            found[path.name] = text
    return found


def problems(expected: dict[str, str], actual: dict[str, str]) -> list[str]:
    """One line for each generated file that is missing, unexpected or different."""
    report = []
    for name in sorted(set(expected) | set(actual)):
        if name not in actual:
            report.append(f"missing {name}")
        elif name not in expected:
            report.append(f"unexpected generated file {name}")
        elif actual[name] != expected[name]:
            report.append(f"{name} differs from the XML")
    return report


def write(expected: dict[str, str], out: pathlib.Path) -> None:
    """Write the generated files and remove a generated file the XML no longer produces."""
    for name in generated_on_disk(out):
        if name not in expected:
            (out / name).unlink()
    for name, text in expected.items():
        (out / name).write_text(text, encoding="utf-8")


def main(argv: list[str]) -> int:
    """Write the bindings, or check them when `--check` is present."""
    expected = assemble(SPEC)
    if "--check" in argv:
        report = problems(expected, generated_on_disk(OUT))
        if report:
            print("Wayland bindings are out of date; run python3 tools/wlgen/main.py")
            for line in report:
                print("  - " + line)
            return 1
        print(f"Wayland bindings are current ({len(expected)} files).")
        return 0
    write(expected, OUT)
    print(f"wrote {len(expected)} Wayland binding files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
