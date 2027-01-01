"""Tests for the Wayland binding generator. No display is opened."""

from __future__ import annotations

import pathlib
import unittest

import re

import build
import emit
import main
import model
import protocols

NAME = re.compile(r'^pub const [A-Z0-9_]+_NAME: str = "([^"]+)"$')

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = ROOT / "crates" / "theia" / "spec"

TINY = """
<protocol name="demo">
  <interface name="wl_demo" version="2">
    <request name="bind"><arg name="id" type="new_id"/></request>
    <request name="destroy" type="destructor" since="2"/>
    <event name="done">
      <arg name="surface" type="object" interface="wl_surface" allow-null="true"/>
    </event>
    <enum name="error" bitfield="true">
      <entry name="bad" value="0x2" since="2"/>
    </enum>
  </interface>
</protocol>
"""


class ParseTests(unittest.TestCase):
    def test_signatures_nullability_and_destructor(self):
        iface = model.parse_protocol(TINY, frozenset({"wl_demo"}))[0]
        self.assertEqual(iface.requests[0].signature(), "sun")
        self.assertFalse(iface.requests[0].destructor)
        self.assertTrue(iface.requests[1].destructor)
        self.assertEqual(iface.requests[1].signature(), "")
        self.assertEqual(iface.events[0].signature(), "?o")
        self.assertEqual(iface.enums[0].entries[0].value, 2)
        self.assertTrue(iface.enums[0].bitfield)

    def test_a_missing_interface_is_refused(self):
        with self.assertRaises(ValueError):
            model.parse_protocol(TINY, frozenset({"wl_other"}))

    def test_an_unknown_argument_type_is_refused(self):
        text = TINY.replace('type="new_id"', 'type="widget"')
        with self.assertRaises(ValueError):
            model.parse_protocol(text, None)


class RealSpecTests(unittest.TestCase):
    def setUp(self):
        self.files = build.assemble(SPEC)

    def _iface(self, filename: str, name: str):
        text = (SPEC / filename).read_text(encoding="utf-8")
        return model.parse_protocol(text, frozenset({name}))[0]

    def test_each_required_protocol_is_generated(self):
        names = set()
        for text in self.files.values():
            for line in text.splitlines():
                found = NAME.match(line)
                if found:
                    names.add(found.group(1))
        self.assertEqual(names, set(protocols.REQUIRED))
        self.assertNotIn("wl_pointer", names)
        self.assertNotIn("wl_pointer.blood", self.files)

    def test_wire_facts_match_the_xml(self):
        seat = self._iface("wayland.xml", "wl_seat")
        self.assertEqual(seat.version, 11)
        self.assertEqual(seat.requests[1].name, "get_keyboard")
        self.assertEqual(seat.requests[1].signature(), "n")
        keyboard = self._iface("wayland.xml", "wl_keyboard")
        self.assertEqual(keyboard.events[0].signature(), "uhu")
        shell = self._iface("xdg-shell.xml", "xdg_wm_base")
        self.assertEqual(shell.version, 7)
        self.assertEqual(shell.requests[2].signature(), "no")
        motion = self._iface("relative-pointer-unstable-v1.xml", "zwp_relative_pointer_v1")
        self.assertEqual(motion.events[0].signature(), "uuffff")
        lock = self._iface("pointer-constraints-unstable-v1.xml", "zwp_pointer_constraints_v1")
        self.assertEqual(lock.requests[1].signature(), "noo?ou")

    def test_rendered_text_carries_those_facts(self):
        self.assertIn('pub const WL_SEAT_REQ_GET_KEYBOARD_SIG: str = "n"\n', self.files["wl_seat.blood"])
        self.assertIn('pub const WL_KEYBOARD_EVT_KEYMAP_SIG: str = "uhu"\n', self.files["wl_keyboard.blood"])
        self.assertIn('pub const XDG_WM_BASE_REQ_GET_XDG_SURFACE_SIG: str = "no"\n', self.files["xdg_wm_base.blood"])
        self.assertIn('pub const INTERFACE_COUNT: u32 = 12\n', self.files["spec_release.blood"])

    def test_every_generated_file_is_short_and_documented(self):
        for name, text in self.files.items():
            lines = text.splitlines()
            self.assertLessEqual(len(lines), 150, msg=name)
            self.assertTrue(lines[0].startswith("// " + emit.MARKER), msg=name)
            for index, line in enumerate(lines):
                if line.startswith("pub const "):
                    self.assertTrue(lines[index - 1].startswith("///"), msg=f"{name}:{index}")


class DriftTests(unittest.TestCase):
    def test_a_difference_is_reported_and_a_match_is_not(self):
        expected = {"wl_seat.blood": "same\n"}
        self.assertEqual(main.problems(expected, dict(expected)), [])
        self.assertEqual(main.problems(expected, {}), ["missing wl_seat.blood"])
        report = main.problems(expected, {"wl_seat.blood": "other\n", "extra.blood": "x\n"})
        self.assertEqual(report, [
            "unexpected generated file extra.blood",
            "wl_seat.blood differs from the XML",
        ])
