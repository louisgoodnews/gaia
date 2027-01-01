"""Build the generated binding text from the vendored protocol XML (TASK-007)."""

from __future__ import annotations

import pathlib
import re

from emit import line_count, render_interface, render_spec
from model import parse_protocol
from protocols import RELEASE, REQUIRED, SELECTION

CONST = re.compile(r"^pub const ([A-Z0-9_]+):", re.MULTILINE)
MAX_LINES = 150


def assemble(spec_dir: pathlib.Path) -> dict[str, str]:
    """Map each generated file name to its Blood text. Refuses a missing required interface."""
    files: dict[str, str] = {}
    seen: dict[str, str] = {}
    for filename, only in SELECTION.items():
        text = (spec_dir / filename).read_text(encoding="utf-8")
        for iface in parse_protocol(text, only):
            if iface.name in seen:
                raise ValueError(f"{iface.name} is in {seen[iface.name]} and {filename}")
            seen[iface.name] = filename
            rendered = render_interface(iface, filename, RELEASE[filename])
            overlap = set(rendered) & set(files)
            if overlap:
                raise ValueError("duplicate file: " + ", ".join(sorted(overlap)))
            files.update(rendered)
    missing = [name for name in REQUIRED if name not in seen]
    if missing:
        raise ValueError("missing required interface: " + ", ".join(missing))
    extra = sorted(set(seen) - set(REQUIRED))
    if extra:
        raise ValueError("unexpected interface: " + ", ".join(extra))
    files["spec_release.blood"] = render_spec(len(seen))
    _reject_long_or_duplicate(files)
    return files


def _reject_long_or_duplicate(files: dict[str, str]) -> None:
    names: dict[str, str] = {}
    for out_name, body in files.items():
        count = line_count(body)
        if count > MAX_LINES:
            raise ValueError(f"{out_name} has {count} lines")
        for const_name in CONST.findall(body):
            if const_name in names:
                raise ValueError(f"{const_name} is in {names[const_name]} and {out_name}")
            names[const_name] = out_name
