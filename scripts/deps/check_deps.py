#!/usr/bin/env python3
"""Every package dependency must be a Gaia package in this workspace (ADR 0002, contract section 3).

Blood's std is the language and needs no entry in a manifest. Any other dependency, including a
package from Blood's pkg/ directory, fails the check. A package may depend only on a member of
workspace.blood that is a Gaia package. Allowing anything else needs a new ADR, and then this check
is changed by that ADR.

Usage:
    python3 scripts/deps/check_deps.py        check the workspace at the repository root

Standard library only.
"""

from __future__ import annotations

import glob
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
MEMBERS = re.compile(r"members:\s*\[(.*?)\]", re.DOTALL)
QUOTED = re.compile(r'"([^"]+)"')
NAME = re.compile(r'^\s*name:\s*"([^"]+)"', re.MULTILINE)
DEP = re.compile(r'Dep\s*\{\s*name:\s*"([^"]+)"')


def member_dirs(root: pathlib.Path) -> list[pathlib.Path]:
    """The package folders the workspace lists, with globs such as crates/* expanded."""
    text = (root / "workspace.blood").read_text(encoding="utf-8")
    found = MEMBERS.search(text)
    if not found:
        raise SystemExit("error: workspace.blood lists no members")
    folders = []
    for pattern in QUOTED.findall(found.group(1)):
        for match in sorted(glob.glob(str(root / pattern))):
            folders.append(pathlib.Path(match))
    return folders


def packages(root: pathlib.Path) -> dict[str, list[str]]:
    """Each workspace package's name, mapped to the names it depends on."""
    result = {}
    for folder in member_dirs(root):
        manifest = folder / "package.blood"
        if not manifest.exists():
            continue
        text = manifest.read_text(encoding="utf-8")
        name = NAME.search(text)
        if not name:
            raise SystemExit(f"error: {manifest.relative_to(root)} has no name")
        result[name.group(1)] = DEP.findall(text)
    return result


def problems(root: pathlib.Path) -> list[str]:
    """One line for each dependency that is not a Gaia package in this workspace."""
    found = packages(root)
    report = []
    for package, deps in sorted(found.items()):
        for dep in deps:
            if dep not in found:
                report.append(f"{package} depends on {dep}, which is not a Gaia package in this workspace (ADR 0002)")
    return report


def main() -> int:
    report = problems(ROOT)
    if report:
        print("Dependency checks failed:")
        for line in report:
            print("  - " + line)
        return 1
    print(f"Dependency checks passed ({len(packages(ROOT))} packages).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
