#!/usr/bin/env python3
"""The project name, kept in one place: project.toml.

The name is set once in project.toml, and the scripts read it from there. The Blood packages cannot
read that file, so the app package and each library under crates/ must be renamed by hand. `check`
reports each package that does not match.

The app package lives in app/ and is named as the project. Each library in crates/<part>/ is named
`<project>.<part>`, which is also its namespace. A crates/ folder without a package.blood is reported.

Usage:
    python3 scripts/project/project.py name     print the project name
    python3 scripts/project/project.py check    compare the packages with the name

Standard library only. Needs Python 3.11 or later, for tomllib.
"""

from __future__ import annotations

import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONFIG = ROOT / "project.toml"
APP = "app"
NAME_LINE = re.compile(r'^\s*name:\s*"([^"]+)"', re.MULTILINE)


def project_name(config: pathlib.Path = CONFIG) -> str:
    """The `name` key of project.toml. Raises ValueError when it is missing or empty."""
    with open(config, "rb") as handle:
        name = tomllib.load(handle).get("name", "")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"{config.name} must set a non-empty `name`")
    return name.strip()


def library_dirs(root: pathlib.Path = ROOT) -> list:
    """The folders under crates/, as paths relative to the root, in name order."""
    crates = root / "crates"
    if not crates.is_dir():
        return []
    return [f"crates/{path.name}" for path in sorted(crates.iterdir()) if path.is_dir()]


def expected_packages(name: str, root: pathlib.Path = ROOT) -> dict:
    """The package name each package folder must have: the app, then one per library folder."""
    expected = {APP: name}
    for folder in library_dirs(root):
        expected[folder] = f"{name}.{folder.rsplit('/', 1)[-1]}"
    return expected


def found_packages(root: pathlib.Path = ROOT) -> dict:
    """The name in each folder's package.blood, or None when the file or its name is missing."""
    found = {}
    for folder in [APP, *library_dirs(root)]:
        manifest = root / folder / "package.blood"
        if not manifest.exists():
            found[folder] = None
            continue
        match = NAME_LINE.search(manifest.read_text(encoding="utf-8"))
        found[folder] = match.group(1) if match else None
    return found


def mismatches(expected: dict, found: dict) -> list:
    return [
        f"{folder}/package.blood says {found.get(folder)!r}, project.toml implies {expected[folder]!r}"
        for folder in expected
        if found.get(folder) != expected[folder]
    ]


def main(argv: list) -> int:
    command = argv[1] if len(argv) > 1 else ""
    if command == "name":
        print(project_name())
        return 0
    if command == "check":
        expected = expected_packages(project_name())
        problems = mismatches(expected, found_packages())
        if problems:
            print("Project name checks failed:", file=sys.stderr)
            for problem in problems:
                print(f"  - {problem}", file=sys.stderr)
            return 1
        print(f"Project name {expected[APP]!r} matches all {len(expected)} packages.")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
