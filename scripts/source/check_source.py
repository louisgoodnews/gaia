#!/usr/bin/env python3
"""Source checks for Rust code.

1. Every .rs file in the repository has at most MAX_LINES lines.
   Modules and crates have no line limit; they grow by adding files.
2. Every top-level item in a crate's src/ tree (outside any tests/ directory) has a `///` doc
   comment directly above it.
3. Every such item has a Markdown page at
       docs/src/<crate>/<path of the .rs file without extension>/<kind>_<name>.md
   for example docs/src/my_crate/parser/tokens/function_split.md.
4. Every .rs file starts with a `//!` comment, after any blank lines.
5. No inherent `impl` block (one without `for`) has a method that takes `&mut self`, as principle
   4 requires. Trait implementations are allowed to.

Usage:
    python3 scripts/source/check_source.py

Standard library only.
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOCS_SRC = ROOT / "docs" / "src"
MAX_LINES = 150
SKIPPED_DIRS = {"target", ".git", "worktrees"}

ITEM = re.compile(
    r"^(?:pub(?:\([a-z]+\))?\s+)?(?:(?:const|async|unsafe)\s+)*"
    r"(fn|struct|enum|trait|type|const|static)\s+([A-Za-z_]\w*)"
)
KIND_WORDS = {
    "fn": "function", "struct": "struct", "enum": "enum", "trait": "trait",
    "type": "type", "const": "const", "static": "static",
}


def rust_files():
    for path in sorted(ROOT.rglob("*.rs")):
        if not SKIPPED_DIRS & set(path.relative_to(ROOT).parts):
            yield path


def crate_dir(path: pathlib.Path):
    for parent in path.parents:
        if (parent / "Cargo.toml").exists():
            return parent
    return None


def crate_name(crate: pathlib.Path) -> str:
    text = (crate / "Cargo.toml").read_text(encoding="utf-8")
    match = re.search(r'^name\s*=\s*"([^"]+)"', text, re.MULTILINE)
    return match.group(1).replace("-", "_") if match else crate.name


def has_doc(lines: list, index: int) -> bool:
    """True when the item at `index` is preceded by a `///` line, skipping attributes."""
    i = index - 1
    while i >= 0 and lines[i].lstrip().startswith("#["):
        i -= 1
    return i >= 0 and lines[i].lstrip().startswith("///")


def item_problems(path: pathlib.Path, crate: pathlib.Path, lines: list) -> list:
    rel = path.relative_to(crate / "src").with_suffix("")
    name_of_crate = crate_name(crate)
    problems = []
    for index, line in enumerate(lines):
        found = ITEM.match(line)
        if not found:
            continue
        kind, name = found.groups()
        where = f"{path.relative_to(ROOT).as_posix()}:{index + 1}"
        if not has_doc(lines, index):
            problems.append(f"{where}: {name} has no /// doc comment")
        doc = DOCS_SRC / name_of_crate / rel / f"{KIND_WORDS[kind]}_{name}.md"
        if not doc.exists():
            problems.append(f"{where}: missing {doc.relative_to(ROOT).as_posix()}")
    return problems


def has_module_comment(lines: list) -> bool:
    """True when the first non-blank line is a `//!` comment."""
    first = next((line for line in lines if line.strip()), "")
    return first.lstrip().startswith("//!")


INHERENT_IMPL = re.compile(r"^impl\b(?!.* for\b)")
MUT_SELF_METHOD = re.compile(r"^\s+(?:pub(?:\([a-z]+\))?\s+)?fn\s+\w+\s*(?:<[^>]*>)?\(\s*&mut\s+self")


def mut_self_problems(path: pathlib.Path, lines: list) -> list:
    """Lists `&mut self` methods in inherent impl blocks. A top-level line ends the block before it."""
    problems = []
    inside_inherent = False
    for index, line in enumerate(lines):
        if line and not line[0].isspace():
            inside_inherent = bool(INHERENT_IMPL.match(line))
        elif inside_inherent and MUT_SELF_METHOD.match(line):
            where = f"{path.relative_to(ROOT).as_posix()}:{index + 1}"
            problems.append(f"{where}: &mut self method in an inherent impl (principle 4)")
    return problems


def check_file(path: pathlib.Path, problems: list) -> None:
    rel = path.relative_to(ROOT).as_posix()
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) > MAX_LINES:
        problems.append(f"{rel}: {len(lines)} lines, limit is {MAX_LINES}")
    if not has_module_comment(lines):
        problems.append(f"{rel}: no //! comment at the top of the file")
    problems.extend(mut_self_problems(path, lines))

    crate = crate_dir(path)
    if crate is None:
        problems.append(f"{rel}: not inside a crate (no Cargo.toml above it)")
        return
    src = crate / "src"
    if src not in path.parents or "tests" in path.relative_to(src).parts:
        return
    problems.extend(item_problems(path, crate, lines))


def main() -> int:
    problems: list = []
    files = list(rust_files())
    for path in files:
        check_file(path, problems)
    if problems:
        print("Source checks failed:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print(f"Source checks passed ({len(files)} .rs files).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
