"""Unit tests for scripts/protocol/check_schema.py. Run with: python3 -m unittest discover -s scripts/protocol -p 'test_*.py'"""

from __future__ import annotations

import pathlib
import tempfile
import unittest

import check_schema as cs

BANNER = """command = "banner"
version = {version}

[request]

[response]
text = "str"
"""
SOURCE = "pub const BANNER_VERSION: u32 = {version}\n"


class SchemaCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.schemas = self.root / "schema"
        self.schemas.mkdir()
        self.source = self.root / "src"
        self.source.mkdir()
        self.lock = self.schemas / "lock.toml"
        self.write_schema("banner", BANNER.format(version=1))
        self.write_source(1)
        cs.write_lock(self.schemas, self.lock)

    def tearDown(self):
        self.tmp.cleanup()

    def write_schema(self, name: str, text: str) -> None:
        (self.schemas / f"{name}.toml").write_text(text, encoding="utf-8")

    def write_source(self, version: int) -> None:
        (self.source / "banner.blood").write_text(SOURCE.format(version=version), encoding="utf-8")

    def problems(self):
        return cs.check(self.schemas, self.lock, self.source)

    def test_unchanged_schema_passes(self):
        self.assertEqual(self.problems(), [])

    def test_change_without_bump_fails(self):
        self.write_schema("banner", BANNER.format(version=1).replace('text = "str"', 'text = "str"\nextra = "u32"'))
        problems = self.problems()
        self.assertTrue(any("changed without a version bump" in p for p in problems), problems)

    def test_comment_only_change_passes(self):
        self.write_schema("banner", "# A new comment.\n" + BANNER.format(version=1))
        self.assertEqual(self.problems(), [])

    def test_bump_not_recorded_in_lock_fails(self):
        self.write_schema("banner", BANNER.format(version=2).replace('text = "str"', 'text = "str"\nextra = "u32"'))
        self.write_source(2)
        problems = self.problems()
        self.assertTrue(any("not recorded in the lock" in p for p in problems), problems)

    def test_bump_recorded_in_lock_passes(self):
        self.write_schema("banner", BANNER.format(version=2).replace('text = "str"', 'text = "str"\nextra = "u32"'))
        self.write_source(2)
        cs.write_lock(self.schemas, self.lock)
        self.assertEqual(self.problems(), [])

    def test_version_lower_than_lock_fails(self):
        self.lock.write_text(self.lock.read_text().replace("version = 1", "version = 3"), encoding="utf-8")
        self.write_schema("banner", BANNER.format(version=2))
        self.write_source(2)
        problems = self.problems()
        self.assertTrue(any("lower than the recorded" in p for p in problems), problems)

    def test_served_constant_must_match_schema(self):
        self.write_source(2)
        problems = self.problems()
        self.assertTrue(any("BANNER_VERSION is 2" in p for p in problems), problems)

    def test_missing_constant_fails(self):
        (self.source / "banner.blood").write_text("// nothing\n", encoding="utf-8")
        problems = self.problems()
        self.assertTrue(any("no `pub const BANNER_VERSION" in p for p in problems), problems)

    def test_new_command_without_lock_entry_fails(self):
        self.write_schema("stepping", BANNER.format(version=1).replace("banner", "stepping"))
        problems = self.problems()
        self.assertTrue(any(p.startswith("stepping: not recorded") for p in problems), problems)

    def test_recorded_command_without_schema_fails(self):
        (self.schemas / "banner.toml").unlink()
        problems = self.problems()
        self.assertTrue(any("has no schema file" in p for p in problems), problems)

    def test_unknown_field_type_fails(self):
        self.write_schema("banner", BANNER.format(version=1).replace('text = "str"', 'text = "Text"'))
        problems = self.problems()
        self.assertTrue(any("has type 'Text'" in p for p in problems), problems)

    def test_unparseable_schema_fails(self):
        self.write_schema("banner", "command = \n")
        problems = self.problems()
        self.assertTrue(any("does not parse" in p for p in problems), problems)

    def test_write_lock_refuses_a_bad_schema(self):
        self.write_schema("banner", BANNER.format(version=1).replace('text = "str"', 'text = "Text"'))
        with self.assertRaises(ValueError):
            cs.write_lock(self.schemas, self.lock)

    def test_committed_schemas_pass(self):
        self.assertEqual(cs.check(), [])


if __name__ == "__main__":
    unittest.main()
