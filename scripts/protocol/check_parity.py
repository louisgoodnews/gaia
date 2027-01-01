#!/usr/bin/env python3
"""The CLI parity check. Every action of the gaia command has a protocol command with the same effect.

The gaia command's actions are the engine calls its source makes: qualified calls such as `gaia.core.banner(`,
found in app/*.blood (test files excluded). They are derived from the source, so a new call in the command is seen
without anyone listing it. Each action must be declared in app/cli_actions.toml, with the protocol command that has
the same effect. The check fails when:

1. the table does not parse, or an entry lacks `call` or `protocol`, or two entries name the same call;
2. the command source makes a call the table does not declare: a CLI action with no protocol counterpart;
3. the table declares a call the command source no longer makes: a stale entry;
4. an entry's protocol command has no schema in crates/protocol/schema;
5. an entry's protocol command has a schema but the dispatcher (crates/protocol/dispatch.blood) does not route it.

The derived list is explicit in the table, and the command source is the only place a call can come from: a
qualified path in app/*.blood is either declared or a failure. Standard library only. Needs Python 3.11 or later.

Usage:
    python3 scripts/protocol/check_parity.py          check the CLI's actions against the protocol
    python3 scripts/protocol/check_parity.py --list   print each CLI action and its protocol command
"""

from __future__ import annotations

import pathlib
import re
import sys
import tomllib
from typing import Dict, List, Optional, Tuple

ROOT = pathlib.Path(__file__).resolve().parents[2]
APP = ROOT / "app"
PROTOCOL = ROOT / "crates" / "protocol"
SCHEMA_DIR = PROTOCOL / "schema"
DISPATCH = PROTOCOL / "dispatch.blood"
TABLE = APP / "cli_actions.toml"
TEST_SUFFIX = "_tests.blood"
# A qualified engine path: `gaia.` then at least two dotted words, then an opening parenthesis.
CALL = re.compile(r"\bgaia\.[a-z_]\w*(?:\.[a-z_]\w*)+\s*\(")


def cli_calls(app: pathlib.Path = APP) -> Dict[str, List[str]]:
    """Every qualified engine call in the command source, mapped to the files that make it. Comments are ignored."""
    calls: Dict[str, List[str]] = {}
    for path in sorted(app.glob("*.blood")):
        if path.name.endswith(TEST_SUFFIX):
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            code = line.split("//", 1)[0]
            for match in CALL.finditer(code):
                name = match.group(0).rstrip("( \t")
                files = calls.setdefault(name, [])
                if path.name not in files:
                    files.append(path.name)
    return calls


def load_table(table: pathlib.Path = TABLE) -> Tuple[List[dict], List[str]]:
    """The declared actions, and any problems with the table's shape."""
    if not table.exists():
        return [], [f"{table.name}: missing; declare the gaia command's actions there"]
    try:
        with open(table, "rb") as handle:
            data = tomllib.load(handle)
    except tomllib.TOMLDecodeError as error:
        return [], [f"{table.name}: does not parse: {error}"]
    problems: List[str] = []
    actions = data.get("action", [])
    seen: Dict[str, int] = {}
    for index, entry in enumerate(actions, start=1):
        for key in ("call", "protocol"):
            if not isinstance(entry.get(key), str) or not entry.get(key):
                problems.append(f"{table.name}: action {index} has no `{key}`")
        call = entry.get("call")
        if isinstance(call, str):
            if call in seen:
                problems.append(f"{table.name}: {call} is declared twice")
            seen[call] = index
    return actions, problems


def variant(command: str) -> str:
    """The Request variant the dispatcher names for a command: list_systems becomes ListSystems."""
    return "".join(part.capitalize() for part in command.split("_"))


def check(
    app: pathlib.Path = APP,
    table: pathlib.Path = TABLE,
    schema_dir: pathlib.Path = SCHEMA_DIR,
    dispatch: pathlib.Path = DISPATCH,
) -> Tuple[List[Tuple[str, str]], List[str]]:
    """The CLI actions as (call, protocol command) pairs, and every problem. An empty problem list passes."""
    actions, problems = load_table(table)
    calls = cli_calls(app)
    declared = {entry.get("call"): entry.get("protocol") for entry in actions if isinstance(entry.get("call"), str)}
    dispatched = dispatch.read_text(encoding="utf-8") if dispatch.exists() else ""
    schemas = {path.stem for path in schema_dir.glob("*.toml") if path.name != "lock.toml"}
    for call, files in calls.items():
        if call not in declared:
            problems.append(f"{call} (in {', '.join(files)}) is a CLI action with no entry in {table.name}: no protocol counterpart")
    for call in declared:
        if call not in calls:
            problems.append(f"{table.name}: {call} is declared, but the command source no longer makes it")
    pairs = []
    for entry in actions:
        call, command = entry.get("call"), entry.get("protocol")
        if not isinstance(call, str) or not isinstance(command, str):
            continue
        pairs.append((call, command))
        if command not in schemas:
            problems.append(f"{call}: protocol command `{command}` has no schema in {schema_dir.name}/")
        elif f"Request.{variant(command)}(" not in dispatched:
            problems.append(f"{call}: protocol command `{command}` is not routed by {dispatch.name}")
    return pairs, problems


def main(argv: Optional[List[str]] = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args not in ([], ["--list"]):
        print("usage: check_parity.py [--list]", file=sys.stderr)
        return 2
    pairs, problems = check()
    if "--list" in args:
        for call, command in pairs:
            print(f"{call} -> {command}")
    for problem in problems:
        print(f"protocol parity: {problem}")
    if problems:
        return 1
    print(f"protocol parity: {len(pairs)} CLI action(s), each with a protocol command")
    return 0


if __name__ == "__main__":
    sys.exit(main())
