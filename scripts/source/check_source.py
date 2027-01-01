#!/usr/bin/env python3
"""Source checks for Blood code.

1. Every .blood file in the repository has at most MAX_LINES lines. Packages have no line limit;
   they grow by adding files.
2. Every .blood file starts, after any blank lines, with a `//` comment that says what it is for.
3. Every top-level item in a package's source (outside tests: files named *_tests.blood, and any
   tests/ folder) has a `///` doc comment directly above it, attributes excepted.
4. Every .blood file lies inside a package: a package.blood or workspace.blood is in an ancestor folder.
   The manifests themselves are exempt from rules 2 and 3.

The per-item Markdown pages of the Rust template are not checked: Blood's `blood show --docs` reads
the `///` comments directly. See docs/decisions/DEC-001 for the change.

Usage:
    python3 scripts/source/check_source.py

Standard library only.
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
MAX_LINES = 150
SKIPPED_DIRS = {"target", ".git", "worktrees"}
TEST_SUFFIX = "_tests.blood"
MANIFESTS = ("package.blood", "workspace.blood")

# An item line: an optional @attribute and visibility, then the keyword and a name. A method is
# written `fn Type.name`, so the name may contain dots.
ITEM = re.compile(
    r"^(?:@[\w.]+(?:\([^)]*\))?\s+)*(?:(?:pub|priv)\s+)?"
    r"(fn|struct|enum|trait|type|const|static)\s+([A-Za-z_][\w.]*)"
)
KIND_WORDS = {
    "fn": "function", "struct": "struct", "enum": "enum", "trait": "trait",
    "type": "type", "const": "const", "static": "static",
}


def blood_files():
    for path in sorted(ROOT.rglob("*.blood")):
        if not SKIPPED_DIRS & set(path.relative_to(ROOT).parts):
            yield path


def is_test_file(path: pathlib.Path) -> bool:
    """True for a test file, which is exempt from the documentation rule."""
    return path.name.endswith(TEST_SUFFIX) or "tests" in path.relative_to(ROOT).parts


def has_package(path: pathlib.Path) -> bool:
    """True when a package.blood or workspace.blood lies in a folder above the file, inside the repo."""
    for parent in path.parents:
        if any((parent / manifest).exists() for manifest in MANIFESTS):
            return True
        if parent == ROOT:
            return False
    return False


def has_doc(lines: list, index: int) -> bool:
    """True when the item at `index` is preceded by a `///` line, skipping blank lines."""
    i = index - 1
    while i >= 0 and not lines[i].strip():
        i -= 1
    return i >= 0 and lines[i].lstrip().startswith("///")


def item_problems(path: pathlib.Path, lines: list) -> list:
    problems = []
    for index, line in enumerate(lines):
        found = ITEM.match(line)
        if not found:
            continue
        kind, name = found.groups()
        where = f"{path.relative_to(ROOT).as_posix()}:{index + 1}"
        if not has_doc(lines, index):
            problems.append(f"{where}: {KIND_WORDS[kind]} {name} has no /// doc comment")
    return problems


def has_file_comment(lines: list) -> bool:
    """True when the first non-blank line is a `//` comment."""
    first = next((line for line in lines if line.strip()), "")
    return first.lstrip().startswith("//")


def check_file(path: pathlib.Path, problems: list) -> None:
    rel = path.relative_to(ROOT).as_posix()
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) > MAX_LINES:
        problems.append(f"{rel}: {len(lines)} lines, limit is {MAX_LINES}")
    if not has_package(path):
        problems.append(f"{rel}: not inside a package (no package.blood or workspace.blood above it)")
    if path.name in MANIFESTS:
        return
    if not has_file_comment(lines):
        problems.append(f"{rel}: no // comment at the top of the file")
    if not is_test_file(path):
        problems.extend(item_problems(path, lines))


def main() -> int:
    problems: list = []
    files = list(blood_files())
    for path in files:
        check_file(path, problems)
    if problems:
        print("Source checks failed:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print(f"Source checks passed ({len(files)} .blood files).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
