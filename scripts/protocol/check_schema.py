#!/usr/bin/env python3
"""The control protocol's schema check. Every command's schema must change only with a version bump.

Each command has a schema file, crates/protocol/schema/<command>.toml, that gives its version and the
fields of its request and response. The lock, crates/protocol/schema/lock.toml, records for each command
the version last released and a digest of its schema. The check fails when:

1. a schema file does not parse, or names a field type the protocol does not have;
2. a command has no entry in the lock, or the lock has an entry for a command with no schema;
3. a schema's digest differs from the lock while its version is the same: it changed without a bump;
4. a schema's version differs from the lock's: a bump, or a lower version, that the lock does not record;
5. the Blood source does not declare `pub const <COMMAND>_VERSION: u32 = <version>`, so the served version
   is the schema's version.

After a deliberate change and bump, run `python3 scripts/protocol/check_schema.py lock` to record it.

Usage:
    python3 scripts/protocol/check_schema.py          check the schemas against the lock
    python3 scripts/protocol/check_schema.py lock     record the current schemas in the lock

Standard library only. Needs Python 3.11 or later, for tomllib.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import re
import sys
import tomllib
from typing import Dict, List, Optional

ROOT = pathlib.Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "crates" / "protocol"
SCHEMA_DIR = PROTOCOL / "schema"
LOCK = SCHEMA_DIR / "lock.toml"
FIELD_TYPES = ("str", "u32", "u64", "i64", "bool")
LOCK_HEADER = (
    "# The versions the gate last recorded, one table per command: the version and a digest of its schema.\n"
    "# Written by `python3 scripts/protocol/check_schema.py lock`. Never edit it by hand.\n"
)


def load_schemas(schema_dir: pathlib.Path = SCHEMA_DIR) -> Dict[str, dict]:
    """Every schema file, keyed by command name. Raises ValueError for a file that does not parse."""
    schemas: Dict[str, dict] = {}
    for path in sorted(schema_dir.glob("*.toml")):
        if path.name == "lock.toml":
            continue
        try:
            with open(path, "rb") as handle:
                schema = tomllib.load(handle)
        except tomllib.TOMLDecodeError as error:
            raise ValueError(f"{path.name}: does not parse: {error}") from error
        schemas[path.stem] = schema
    return schemas


def schema_problems(name: str, schema: dict) -> List[str]:
    """The problems with one schema's shape: its command name, version and field types."""
    problems = []
    if schema.get("command") != name:
        problems.append(f"{name}: `command` must be \"{name}\"")
    version = schema.get("version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        problems.append(f"{name}: `version` must be an integer of 1 or more")
    for section in ("request", "response"):
        fields = schema.get(section)
        if not isinstance(fields, dict):
            problems.append(f"{name}: missing the [{section}] table")
            continue
        for field, kind in fields.items():
            if kind not in FIELD_TYPES:
                problems.append(f"{name}: {section}.{field} has type {kind!r}, not one of {', '.join(FIELD_TYPES)}")
    return problems


def digest(schema: dict) -> str:
    """A SHA-256 digest of the schema's command, version, request and response. Comments and layout do not change it."""
    covered = {key: schema[key] for key in ("command", "version", "request", "response")}
    text = json.dumps(covered, sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_lock(lock: pathlib.Path = LOCK) -> Dict[str, dict]:
    """The lock's entries, keyed by command name. An absent lock has no entries."""
    if not lock.exists():
        return {}
    with open(lock, "rb") as handle:
        return tomllib.load(handle)


def served_version_problems(name: str, version: int, source: pathlib.Path) -> List[str]:
    """The Blood source must declare the version constant for the command, with the schema's version."""
    constant = f"{name.upper()}_VERSION"
    pattern = re.compile(rf"^pub const {constant}: u32 = (\d+)\s*$", re.MULTILINE)
    declared = [int(match) for path in sorted(source.glob("*.blood")) for match in pattern.findall(path.read_text())]
    if not declared:
        return [f"{name}: no `pub const {constant}: u32` in crates/protocol"]
    if declared != [version]:
        return [f"{name}: {constant} is {declared[0]} in the source, but the schema says {version}"]
    return []


def check(
    schema_dir: pathlib.Path = SCHEMA_DIR,
    lock: pathlib.Path = LOCK,
    source: pathlib.Path = PROTOCOL,
) -> List[str]:
    """Every problem with the schemas, against the lock and the source. An empty list passes."""
    try:
        schemas = load_schemas(schema_dir)
    except ValueError as error:
        return [str(error)]
    recorded = load_lock(lock)
    problems: List[str] = []
    for name, schema in schemas.items():
        shape = schema_problems(name, schema)
        problems += shape
        if shape:
            continue
        version = schema["version"]
        entry = recorded.get(name)
        if entry is None:
            problems.append(f"{name}: not recorded in the lock; run `check_schema.py lock` after the change")
        elif version < entry["version"]:
            problems.append(f"{name}: version {version} is lower than the recorded {entry['version']}")
        elif version == entry["version"] and digest(schema) != entry["digest"]:
            problems.append(f"{name}: schema changed without a version bump (still version {version})")
        elif version > entry["version"]:
            problems.append(f"{name}: version {version} is not recorded in the lock; run `check_schema.py lock`")
        elif digest(schema) != entry["digest"]:
            problems.append(f"{name}: schema differs from the lock at the same version; run `check_schema.py lock`")
        problems += served_version_problems(name, version, source)
    for name in recorded:
        if name not in schemas:
            problems.append(f"{name}: recorded in the lock but has no schema file")
    return problems


def write_lock(schema_dir: pathlib.Path = SCHEMA_DIR, lock: pathlib.Path = LOCK) -> None:
    """Records every schema's version and digest in the lock. Refuses to record a schema that has problems."""
    schemas = load_schemas(schema_dir)
    problems = [p for name, schema in schemas.items() for p in schema_problems(name, schema)]
    if problems:
        raise ValueError("; ".join(problems))
    lines = [LOCK_HEADER]
    for name in sorted(schemas):
        lines.append(f'\n[{name}]\nversion = {schemas[name]["version"]}\ndigest = "{digest(schemas[name])}"\n')
    lock.write_text("".join(lines), encoding="utf-8")


def main(argv: Optional[List[str]] = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["lock"]:
        try:
            write_lock()
        except ValueError as error:
            print(f"error: {error}", file=sys.stderr)
            return 1
        print(f"recorded {LOCK.relative_to(ROOT)}")
        return 0
    if args:
        print("usage: check_schema.py [lock]", file=sys.stderr)
        return 2
    problems = check()
    for problem in problems:
        print(f"protocol schema: {problem}")
    if problems:
        return 1
    print("protocol schemas match the lock")
    return 0


if __name__ == "__main__":
    sys.exit(main())
