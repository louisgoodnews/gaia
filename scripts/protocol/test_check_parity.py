"""Unit tests for scripts/protocol/check_parity.py. Run with: python3 -m unittest discover -s scripts/protocol -p 'test_*.py'"""

from __future__ import annotations

import pathlib
import tempfile
import unittest

import check_parity as cp

MAIN = """// The gaia command.
namespace gaia

pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } {
    std.sys.Stdio.write_out(gaia.core.banner())?
}
"""
TABLE = """[[action]]
call = "gaia.core.banner"
protocol = "banner"
"""
DISPATCH = "Request.Banner(_) => BANNER_VERSION,\nRequest.Banner(r) => Response.Banner(banner(r)),\n"


class ParityCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.app = self.root / "app"
        self.app.mkdir()
        self.schemas = self.root / "schema"
        self.schemas.mkdir()
        self.dispatch = self.root / "dispatch.blood"
        self.write(self.app / "main.blood", MAIN)
        self.write(self.app / "cli_actions.toml", TABLE)
        self.write(self.schemas / "banner.toml", "command = \"banner\"\nversion = 1\n")
        self.write(self.dispatch, DISPATCH)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, path: pathlib.Path, text: str) -> None:
        path.write_text(text, encoding="utf-8")

    def run_check(self):
        return cp.check(self.app, self.app / "cli_actions.toml", self.schemas, self.dispatch)

    def test_the_repository_passes(self):
        pairs, problems = cp.check()
        self.assertEqual(problems, [])
        self.assertIn(("gaia.core.banner", "banner"), pairs)

    def test_the_declared_banner_action_passes(self):
        pairs, problems = self.run_check()
        self.assertEqual(problems, [])
        self.assertEqual(pairs, [("gaia.core.banner", "banner")])

    def test_a_cli_action_with_no_protocol_counterpart_fails(self):
        self.write(self.app / "main.blood", MAIN.replace("gaia.core.banner()", "gaia.core.banner() + gaia.core.version()"))
        _, problems = self.run_check()
        self.assertTrue(any("gaia.core.version" in p and "no protocol counterpart" in p for p in problems), problems)

    def test_a_new_action_in_a_new_file_fails(self):
        self.write(self.app / "extra.blood", "namespace gaia\nfn go() { gaia.scene.run_once() }\n")
        _, problems = self.run_check()
        self.assertTrue(any("gaia.scene.run_once" in p for p in problems), problems)

    def test_a_call_in_a_comment_is_not_an_action(self):
        self.write(self.app / "main.blood", MAIN + "// gaia.core.version() is not called here\n")
        _, problems = self.run_check()
        self.assertEqual(problems, [])

    def test_a_call_in_a_test_file_is_not_an_action(self):
        self.write(self.app / "main_tests.blood", "test \"x\" { gaia.core.version() }\n")
        _, problems = self.run_check()
        self.assertEqual(problems, [])

    def test_a_declared_action_with_no_protocol_schema_fails(self):
        self.write(self.app / "cli_actions.toml", TABLE.replace('"banner"', '"version"'))
        _, problems = self.run_check()
        self.assertTrue(any("`version` has no schema" in p for p in problems), problems)

    def test_a_protocol_command_the_dispatcher_does_not_route_fails(self):
        self.write(self.dispatch, "Request.Step(_) => STEP_VERSION,\n")
        _, problems = self.run_check()
        self.assertTrue(any("not routed" in p for p in problems), problems)

    def test_a_stale_table_entry_fails(self):
        self.write(self.app / "main.blood", MAIN.replace("gaia.core.banner()", "\"gaia\""))
        _, problems = self.run_check()
        self.assertTrue(any("no longer makes it" in p for p in problems), problems)

    def test_a_missing_table_fails(self):
        (self.app / "cli_actions.toml").unlink()
        _, problems = self.run_check()
        self.assertTrue(any("missing" in p for p in problems), problems)

    def test_a_table_entry_without_a_protocol_key_fails(self):
        self.write(self.app / "cli_actions.toml", TABLE.replace('protocol = "banner"', ""))
        _, problems = self.run_check()
        self.assertTrue(any("has no `protocol`" in p for p in problems), problems)

    def test_a_table_that_does_not_parse_fails(self):
        self.write(self.app / "cli_actions.toml", "[[action\n")
        _, problems = self.run_check()
        self.assertTrue(any("does not parse" in p for p in problems), problems)

    def test_a_call_declared_twice_fails(self):
        self.write(self.app / "cli_actions.toml", TABLE + "\n" + TABLE)
        _, problems = self.run_check()
        self.assertTrue(any("declared twice" in p for p in problems), problems)

    def test_variant_names_follow_the_dispatcher(self):
        self.assertEqual(cp.variant("banner"), "Banner")
        self.assertEqual(cp.variant("list_systems"), "ListSystems")
        self.assertEqual(cp.variant("read_frames"), "ReadFrames")


if __name__ == "__main__":
    unittest.main()
