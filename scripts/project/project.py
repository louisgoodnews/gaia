#!/usr/bin/env python3
"""The project name, kept in one place: project.toml.

The name is set once in project.toml, and the scripts read it from there. The Cargo manifests cannot
read that file, so the root package and the three crates must be renamed by hand. `check` reports
each manifest that does not match.

Usage:
    python3 scripts/project/project.py name     print the project name
    python3 scripts/project/project.py check    compare the manifests with the name

Standard library only. Needs Python 3.11 or later, for tomllib.
"""

from __future__ import annotations

import pathlib
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONFIG = ROOT / "project.toml"
CRATES = ("cli", "logging", "debugging")


def project_name(config: pathlib.Path = CONFIG) -> str:
    """The `name` key of project.toml. Raises ValueError when it is missing or empty."""
    with open(config, "rb") as handle:
        name = tomllib.load(handle).get("name", "")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"{config.name} must set a non-empty `name`")
    return name.strip()


def expected_packages(name: str) -> dict:
    """The package name each manifest must have: the root, then one per standard crate."""
    return {"root": name, **{crate: f"{name}-{crate}" for crate in CRATES}}


def manifest_paths(root: pathlib.Path = ROOT) -> dict:
    return {"root": root / "Cargo.toml", **{c: root / "crates" / c / "Cargo.toml" for c in CRATES}}


def found_packages(root: pathlib.Path = ROOT) -> dict:
    """The package name in each manifest, or None when the manifest is missing."""
    found = {}
    for key, path in manifest_paths(root).items():
        if not path.exists():
            found[key] = None
            continue
        with open(path, "rb") as handle:
            found[key] = tomllib.load(handle).get("package", {}).get("name")
    return found


def mismatches(expected: dict, found: dict) -> list:
    return [
        f"{key}: {manifest_paths()[key].relative_to(ROOT).as_posix()} says {found.get(key)!r}, "
        f"project.toml implies {expected[key]!r}"
        for key in expected
        if found.get(key) != expected[key]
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
        print(f"Project name {expected['root']!r} matches all {len(expected)} manifests.")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
