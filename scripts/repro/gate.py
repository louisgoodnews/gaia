#!/usr/bin/env python3
"""Build-twice reproducibility gate.

Copies the declared inputs into two clean sandboxes, runs the same builder in each, and
compares the products. A difference fails the run and names the input that caused it.
The builder writes `<sandbox>/output` and `<sandbox>/used-inputs` (one relative path per
line, the inputs it actually read).

The builder's environment is only `PATH` from the parent and `GAIA_SANDBOX` set to that
sandbox. The sandbox path is the builder's last argument. A declared path that is absolute,
empty, or contains `..` is rejected, and a symlink is not followed out of the tree.

Usage:
    python3 scripts/repro/gate.py compare --root DIR --input REL [--input REL ...] -- BUILDER...

Exit status: 0 when the two builds agree, 1 when they do not, 2 for a usage error.
Standard library only.
"""

from __future__ import annotations

import dataclasses
import errno
import os
import pathlib
import re
import stat
import subprocess
import sys
import tempfile

# Linux SYMLOOP_MAX. A loop, or a chain that would leave the tree, is rejected.
_MAX_LINKS = 40
_SEPARATORS = re.compile(r"[\\/]+")
OUTPUT_NAME = "output"
USED_NAME = "used-inputs"
PASS_MESSAGE = "pass"


@dataclasses.dataclass(frozen=True)
class Result:
    """One comparison. `passed` is true only when the two products agree."""

    passed: bool
    message: str


class MissingInput(Exception):
    """A declared input, or a product file, is not in the tree."""

    def __init__(self, rel: str) -> None:
        super().__init__(rel)
        self.rel = rel


class OutsideSandbox(Exception):
    """A path is absolute, contains `..`, or a symlink leaves the tree."""

    def __init__(self, rel: str) -> None:
        super().__init__(rel)
        self.rel = rel


def compare(root: pathlib.Path, declared: list[str], builder: list[str]) -> Result:
    """Build `declared` inputs from `root` twice and compare the products.

    `builder` is run once in each sandbox, with the sandbox path appended. Pass means the
    outputs are equal and every used input is declared and identical in both sandboxes.
    """
    rejected = reject_declared(declared)
    if rejected:
        return Result(False, rejected)
    if not builder:
        return Result(False, "fail: builder")
    ordered = sorted(set(declared))
    try:
        return run_pair(pathlib.Path(root), ordered, list(builder))
    except MissingInput as error:
        return Result(False, f"fail: missing {error.rel}")
    except OutsideSandbox as error:
        return Result(False, f"fail: {error.rel}")


def reject_declared(declared: list[str]) -> str | None:
    """The failure message for an illegal declared path, or None when every path is safe."""
    for rel in declared:
        fault = path_fault(rel)
        if fault:
            return f"fail: {fault}"
    return None


def path_fault(rel: str) -> str | None:
    """Why `rel` cannot be a declared input, or None when it is a safe relative path."""
    if rel == "":
        return "empty path"
    if rel[:1] in "/\\" or pathlib.PurePosixPath(rel).is_absolute():
        return "absolute path"
    if pathlib.PureWindowsPath(rel).is_absolute():
        return "absolute path"
    if any(part == ".." for part in raw_parts(rel)):
        return "path contains .."
    return None


def raw_parts(rel: str) -> list[str]:
    """Path components, with empty pieces from repeated separators dropped."""
    return [part for part in _SEPARATORS.split(rel) if part != ""]


def run_pair(root: pathlib.Path, declared: list[str], builder: list[str]) -> Result:
    """Copy, build, and compare. Sandbox A runs before sandbox B."""
    with tempfile.TemporaryDirectory(prefix="gaia-repro-") as tmp:
        sandbox_a = pathlib.Path(tmp) / "a"
        sandbox_b = pathlib.Path(tmp) / "b"
        sandbox_a.mkdir()
        sandbox_b.mkdir()
        copy_declared(root, sandbox_a, declared)
        copy_declared(root, sandbox_b, declared)
        if run_builder(builder, sandbox_a) != 0:
            return Result(False, "fail: builder")
        if run_builder(builder, sandbox_b) != 0:
            return Result(False, "fail: builder")
        return judge(sandbox_a, sandbox_b, declared)


def copy_declared(root: pathlib.Path, sandbox: pathlib.Path, declared: list[str]) -> None:
    """Copy only the declared files. The sandbox starts empty, so undeclared files stay out."""
    for rel in declared:
        data = read_bytes_inside(root, rel)
        if data is None:
            raise MissingInput(rel)
        dest = joined(sandbox, rel)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)


def joined(base: pathlib.Path, rel: str) -> pathlib.Path:
    """`base` / `rel` from safe components. `..` is rejected before this is used to copy."""
    path = base
    for part in raw_parts(rel):
        if part == "..":
            raise OutsideSandbox(rel)
        path = path / part
    return path


def run_builder(builder: list[str], sandbox: pathlib.Path) -> int:
    """Run the builder in `sandbox`. A missing executable is a builder failure."""
    try:
        completed = subprocess.run(
            [*builder, str(sandbox)],
            cwd=sandbox,
            env=builder_env(sandbox),
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except FileNotFoundError:
        return 127
    return completed.returncode


def builder_env(sandbox: pathlib.Path) -> dict[str, str]:
    """The only environment the builder may see.

    A clock or `SOURCE_DATE_EPOCH` in the parent would be an input the declaration cannot name.
    """
    return {"PATH": os.environ.get("PATH", ""), "GAIA_SANDBOX": str(sandbox)}


def judge(sandbox_a: pathlib.Path, sandbox_b: pathlib.Path, declared: list[str]) -> Result:
    """Compare the two products and the inputs each builder says it used."""
    out_a = require_file(sandbox_a, OUTPUT_NAME)
    out_b = require_file(sandbox_b, OUTPUT_NAME)
    used_a = read_used(sandbox_a)
    used_b = read_used(sandbox_b)
    return decide(out_a, out_b, used_a, used_b, declared, sandbox_a, sandbox_b)


def require_file(sandbox: pathlib.Path, rel: str) -> bytes:
    data = read_bytes_inside(sandbox, rel)
    if data is None:
        raise MissingInput(rel)
    return data


def read_used(sandbox: pathlib.Path) -> list[str]:
    """Relative paths the builder listed, one per line. Blank lines are ignored."""
    try:
        text = require_file(sandbox, USED_NAME).decode("utf-8")
    except UnicodeDecodeError as error:
        raise MissingInput(USED_NAME) from error
    return [line for line in text.splitlines() if line != ""]


def decide(
    out_a: bytes,
    out_b: bytes,
    used_a: list[str],
    used_b: list[str],
    declared: list[str],
    sandbox_a: pathlib.Path,
    sandbox_b: pathlib.Path,
) -> Result:
    """Pick the one-line result from the two outputs and the inputs they used."""
    declared_set = set(declared)
    used_paths = sorted(set(used_a) | set(used_b))
    used_left = read_map(sandbox_a, used_paths)
    used_right = read_map(sandbox_b, used_paths)
    declared_left = read_map(sandbox_a, declared)
    declared_right = read_map(sandbox_b, declared)
    differing_used = first_difference(used_paths, used_left, used_right)
    differing_declared = first_difference(declared, declared_left, declared_right)
    declared_match = declared_left == declared_right
    undeclared = [rel for rel in used_paths if rel not in declared_set]
    if out_a == out_b:
        return same_output(undeclared, differing_used)
    if declared_match:
        return hidden_failure(differing_used, undeclared)
    if differing_used:
        return Result(False, f"fail: {differing_used}")
    if differing_declared:
        return Result(False, f"fail: {differing_declared}")
    return Result(False, "fail: hidden input undeclared")


def same_output(undeclared: list[str], differing_used: str | None) -> Result:
    """Equal products still fail when an input was undeclared or differed."""
    if undeclared:
        return Result(False, f"fail: hidden input {undeclared[0]}")
    if differing_used:
        return Result(False, f"fail: {differing_used}")
    return Result(True, PASS_MESSAGE)


def hidden_failure(differing_used: str | None, undeclared: list[str]) -> Result:
    """Outputs differ, but every declared input is identical. The cause is not in the list."""
    if differing_used:
        return Result(False, f"fail: hidden input {differing_used}")
    if undeclared:
        return Result(False, f"fail: hidden input {undeclared[0]}")
    return Result(False, "fail: hidden input undeclared")


def read_map(sandbox: pathlib.Path, paths: list[str]) -> dict[str, bytes | None]:
    """Bytes of each path in the sandbox. None means that side does not have the file."""
    return {rel: read_bytes_inside(sandbox, rel) for rel in paths}


def first_difference(
    paths: list[str],
    left: dict[str, bytes | None],
    right: dict[str, bytes | None],
) -> str | None:
    """The first path, in sorted order, whose bytes differ or that exists on only one side."""
    for rel in sorted(set(paths)):
        if left.get(rel) != right.get(rel):
            return rel
    return None


def read_bytes_inside(base: pathlib.Path, rel: str) -> bytes | None:
    """Bytes of `rel` under `base`, or None when it is absent.

    Symlinks are followed only when the target stays inside `base`. An escape is rejected
    before the outside file is opened.
    """
    path = resolve_inside(base, rel)
    if path is None:
        return None
    return read_regular(path, rel)


def resolve_inside(base: pathlib.Path, rel: str) -> pathlib.Path | None:
    """The regular file `rel` names, or None when it is absent. Raises when it leaves `base`."""
    fault = path_fault(rel)
    if fault:
        raise OutsideSandbox(rel)
    root = base.resolve()
    return walk(root, root, raw_parts(rel), 0, rel)


def walk(
    root: pathlib.Path,
    current: pathlib.Path,
    parts: list[str],
    links: int,
    rel: str,
) -> pathlib.Path | None:
    """Walk `parts` from `current`, following symlinks only while they stay under `root`."""
    if not parts:
        if current == root or not regular_file(current):
            return None
        return current
    part = parts[0]
    if part in (".", ""):
        return walk(root, current, parts[1:], links, rel)
    if part == "..":
        raise OutsideSandbox(rel)
    nxt = normalize_inside(root, current / part)
    if nxt is None:
        raise OutsideSandbox(rel)
    if not os.path.lexists(nxt):
        return None
    if nxt.is_symlink():
        return follow_link(root, nxt, parts[1:], links, rel)
    return walk(root, nxt, parts[1:], links, rel)


def follow_link(
    root: pathlib.Path,
    link: pathlib.Path,
    rest: list[str],
    links: int,
    rel: str,
) -> pathlib.Path | None:
    """Continue the walk at the link target. The target is not opened if it leaves `root`."""
    if links >= _MAX_LINKS:
        raise OutsideSandbox(rel)
    landed = normalize_inside(root, link_target(link))
    if landed is None:
        raise OutsideSandbox(rel)
    return walk(root, landed.parent, [landed.name, *rest], links + 1, rel)


def link_target(path: pathlib.Path) -> pathlib.Path:
    """The symlink target as a path, joined to its parent when the link is relative."""
    raw = pathlib.Path(os.readlink(path))
    if raw.is_absolute():
        return raw
    return path.parent / raw


def normalize_inside(root: pathlib.Path, path: pathlib.Path) -> pathlib.Path | None:
    """Lexical absolute path of `path` when it stays under `root`, else None.

    `normpath` removes `..` without looking at the filesystem, so a link to `../secret` is
    rejected before that file is touched.
    """
    if not path.is_absolute():
        path = root / path
    lexical = pathlib.Path(os.path.normpath(str(path)))
    try:
        lexical.relative_to(root)
    except ValueError:
        return None
    return lexical


def regular_file(path: pathlib.Path) -> bool:
    """True when `path` is a regular file. A symlink is not treated as one."""
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return False
    return stat.S_ISREG(mode)


def read_regular(path: pathlib.Path, rel: str) -> bytes | None:
    """Read a regular file. `O_NOFOLLOW` refuses a symlink that appears after the check."""
    flags = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW
    try:
        fd = os.open(path, flags)
    except FileNotFoundError:
        return None
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise OutsideSandbox(rel) from error
        raise
    with os.fdopen(fd, "rb") as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            return None
        return handle.read()


def main(argv: list[str] | None = None) -> int:
    """CLI entry. Prints the one-line result to stdout."""
    if argv is None:
        argv = sys.argv[1:]
    parsed = parse_cli(argv)
    if isinstance(parsed, str):
        print(parsed, file=sys.stderr)
        return 2
    root, declared, builder = parsed
    result = compare(root, declared, builder)
    print(result.message)
    return 0 if result.passed else 1


def parse_cli(argv: list[str]) -> tuple[pathlib.Path, list[str], list[str]] | str:
    """Split `compare --root DIR --input REL -- builder`. A string return is a usage error."""
    if not argv or argv[0] != "compare":
        return "usage: python3 scripts/repro/gate.py compare --root DIR --input REL -- BUILDER..."
    if "--" not in argv[1:]:
        return "error: expected -- before the builder command"
    split = argv.index("--")
    builder = argv[split + 1 :]
    root, declared, error = parse_gate_args(argv[1:split])
    if error:
        return error
    return root, declared, builder


def parse_gate_args(args: list[str]) -> tuple[pathlib.Path, list[str], str | None]:
    """`--root` and repeated `--input` values. The third item is a usage error, if any."""
    root: pathlib.Path | None = None
    declared: list[str] = []
    index = 0
    while index < len(args):
        flag = args[index]
        if flag not in ("--root", "--input"):
            return pathlib.Path("."), [], f"error: unknown argument {flag}"
        if index + 1 >= len(args):
            return pathlib.Path("."), [], f"error: {flag} needs a value"
        value = args[index + 1]
        if flag == "--root":
            root = pathlib.Path(value)
        else:
            declared.append(value)
        index += 2
    if root is None:
        return pathlib.Path("."), [], "error: --root is required"
    return root, declared, None


if __name__ == "__main__":
    sys.exit(main())
