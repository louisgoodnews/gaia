"""Parse Wayland protocol XML into interfaces, messages and enums (TASK-007)."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass

# Wire letters used by the Wayland scanner. A nullable argument is prefixed with '?'.
WIRE = {
    "int": "i",
    "uint": "u",
    "fixed": "f",
    "string": "s",
    "object": "o",
    "new_id": "n",
    "array": "a",
    "fd": "h",
}
U32_MAX = 0xFFFFFFFF


@dataclass(frozen=True)
class Arg:
    """One message argument."""

    kind: str
    nullable: bool
    interface: str | None


@dataclass(frozen=True)
class Message:
    """One request or event, with its opcode in the interface."""

    name: str
    opcode: int
    since: int
    destructor: bool
    args: tuple[Arg, ...]

    def signature(self) -> str:
        """The Wayland wire signature. A new_id with no interface is 'sun'."""
        parts: list[str] = []
        for arg in self.args:
            if arg.kind == "new_id" and arg.interface is None:
                parts.append("sun")
                continue
            letter = WIRE[arg.kind]
            parts.append("?" + letter if arg.nullable else letter)
        return "".join(parts)


@dataclass(frozen=True)
class Entry:
    """One enum entry."""

    name: str
    value: int
    since: int


@dataclass(frozen=True)
class Enum:
    """One interface enum."""

    name: str
    bitfield: bool
    entries: tuple[Entry, ...]


@dataclass(frozen=True)
class Interface:
    """One protocol interface."""

    name: str
    version: int
    requests: tuple[Message, ...]
    events: tuple[Message, ...]
    enums: tuple[Enum, ...]


def _arg(node: ET.Element) -> Arg:
    kind = node.attrib["type"]
    if kind not in WIRE:
        raise ValueError(f"unknown argument type {kind}")
    return Arg(kind, node.attrib.get("allow-null") == "true", node.attrib.get("interface"))


def _message(node: ET.Element, opcode: int) -> Message:
    since = int(node.attrib.get("since", "1"))
    if since < 1:
        raise ValueError(f"message since is {since}")
    args = tuple(_arg(child) for child in node.findall("arg"))
    return Message(node.attrib["name"], opcode, since, node.attrib.get("type") == "destructor", args)


def _entry(node: ET.Element) -> Entry:
    value = int(node.attrib["value"], 0)
    if value < 0 or value > U32_MAX:
        raise ValueError(f"enum value out of range: {value}")
    since = int(node.attrib.get("since", "1"))
    if since < 1:
        raise ValueError(f"enum since is {since}")
    return Entry(node.attrib["name"], value, since)


def _enum(node: ET.Element) -> Enum:
    entries = tuple(_entry(child) for child in node.findall("entry"))
    return Enum(node.attrib["name"], node.attrib.get("bitfield") == "true", entries)


def _interface(node: ET.Element) -> Interface:
    requests = tuple(_message(child, i) for i, child in enumerate(node.findall("request")))
    events = tuple(_message(child, i) for i, child in enumerate(node.findall("event")))
    enums = tuple(_enum(child) for child in node.findall("enum"))
    version = int(node.attrib["version"])
    if version < 1:
        raise ValueError(f"interface version is {version}")
    return Interface(node.attrib["name"], version, requests, events, enums)


def parse_protocol(text: str, only: frozenset[str] | None) -> tuple[Interface, ...]:
    """The interfaces in one protocol document. `only` restricts the set and must all be present."""
    root = ET.fromstring(text)
    if root.tag != "protocol":
        raise ValueError("root element is not protocol")
    chosen = []
    for node in root.findall("interface"):
        if only is None or node.attrib["name"] in only:
            chosen.append(_interface(node))
    if only is not None:
        missing = sorted(only - {item.name for item in chosen})
        if missing:
            raise ValueError("missing interfaces: " + ", ".join(missing))
    return tuple(chosen)
