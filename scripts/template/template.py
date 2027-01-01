#!/usr/bin/env python3
"""The template's own version, and the changelog of its releases.

TEMPLATE_VERSION holds the version of this template as MAJOR.MINOR.PATCH. TEMPLATE_CHANGELOG.md
has one `## [x.y.z]` heading per release, newest first. `check` fails when the two disagree, or when
there is no release heading at all.

A project built from the template keeps both files unchanged. They record which template version
the project started from, so the project can compare itself with a newer template later.

Usage:
    python3 scripts/template/template.py version    print the template version
    python3 scripts/template/template.py check      check the version against the changelog

Standard library only.
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
VERSION_FILE = ROOT / "TEMPLATE_VERSION"
CHANGELOG = ROOT / "TEMPLATE_CHANGELOG.md"
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
RELEASE_HEADING = re.compile(r"^## \[(\d+\.\d+\.\d+)\]", re.MULTILINE)


def released_versions(changelog_text: str) -> list:
    """The version of each release heading, in the order they appear: newest first."""
    return RELEASE_HEADING.findall(changelog_text)


def problems(version: str, changelog_text: str) -> list:
    """Why the version and the changelog do not agree. An empty list means they agree."""
    if not SEMVER.match(version):
        return [f"TEMPLATE_VERSION is {version!r}, which is not MAJOR.MINOR.PATCH"]
    releases = released_versions(changelog_text)
    if not releases:
        return ["TEMPLATE_CHANGELOG.md has no `## [x.y.z]` release heading"]
    if releases[0] != version:
        return [f"TEMPLATE_VERSION is {version}, but the newest release in the changelog is {releases[0]}"]
    return []


def main(argv: list) -> int:
    command = argv[1] if len(argv) > 1 else ""
    version = VERSION_FILE.read_text(encoding="utf-8").strip()
    if command == "version":
        print(version)
        return 0
    if command == "check":
        found = problems(version, CHANGELOG.read_text(encoding="utf-8"))
        if found:
            print("Template version checks failed:", file=sys.stderr)
            for problem in found:
                print(f"  - {problem}", file=sys.stderr)
            return 1
        print(f"Template version {version} matches its changelog.")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
