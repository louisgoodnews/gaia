"""Unit tests for check_source.py, run against temporary folders that hold a package."""

import pathlib
import tempfile
import unittest
from unittest import mock

import check_source


class SourceCheckTests(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        (self.root / "crates" / "core" / "src").mkdir(parents=True)
        (self.root / "crates" / "core" / "package.blood").write_text(
            'Package {\n    name: "x.core"\n}\n', encoding="utf-8")
        patcher = mock.patch.object(check_source, "ROOT", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, rel: str, text: str) -> pathlib.Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def problems_for(self, rel: str, text: str) -> list:
        path = self.write(rel, text)
        problems: list = []
        check_source.check_file(path, problems)
        return problems


class FileRuleTests(SourceCheckTests):
    def test_a_file_over_the_limit_is_reported(self):
        text = "// long\n" + "\n".join(["x = 1"] * check_source.MAX_LINES) + "\n"
        problems = self.problems_for("crates/core/lib.blood", text)
        self.assertTrue(any("limit is 150" in problem for problem in problems))

    def test_a_file_without_a_leading_comment_is_reported(self):
        problems = self.problems_for("crates/core/lib.blood", "namespace x.core\n")
        self.assertTrue(any("no // comment" in problem for problem in problems))

    def test_a_file_outside_any_package_is_reported(self):
        path = self.root / "loose" / "thing.blood"
        path.parent.mkdir(parents=True)
        path.write_text("// loose\n", encoding="utf-8")
        problems: list = []
        check_source.check_file(path, problems)
        self.assertTrue(any("not inside a package" in problem for problem in problems))

    def test_manifests_are_exempt_from_the_comment_and_doc_rules(self):
        problems = self.problems_for(
            "crates/core/package.blood", 'Package {\n    name: "x.core"\n}\n')
        self.assertEqual(problems, [])


class ItemRuleTests(SourceCheckTests):
    def test_an_undocumented_public_function_is_reported(self):
        text = "// purpose\nnamespace x.core\n\npub fn banner() -> str { \"x\" }\n"
        problems = self.problems_for("crates/core/lib.blood", text)
        self.assertEqual(len(problems), 1)
        self.assertIn("function banner", problems[0])

    def test_a_documented_item_passes(self):
        text = "// purpose\nnamespace x.core\n\n/// Says hi.\npub fn banner() -> str { \"x\" }\n"
        self.assertEqual(self.problems_for("crates/core/lib.blood", text), [])

    def test_attributes_between_the_doc_and_the_item_are_allowed(self):
        text = "// purpose\n/// A colour.\n@derive(Copy) pub enum Colour { Red, Blue }\n"
        self.assertEqual(self.problems_for("crates/core/lib.blood", text), [])

    def test_a_method_name_with_a_dot_is_checked_as_one_item(self):
        text = "// purpose\npub fn Line.total(l: Line) -> u64 { l.qty }\n"
        problems = self.problems_for("crates/core/lib.blood", text)
        self.assertIn("Line.total", problems[0])

    def test_test_files_are_exempt_from_the_doc_rule(self):
        text = "// tests\nnamespace x.core\n\ntest \"banner\" { assert banner() == \"x\" }\n"
        self.assertEqual(self.problems_for("crates/core/lib_tests.blood", text), [])

    def test_the_tests_folder_is_exempt_from_the_doc_rule(self):
        text = "// helper\npub fn helper() -> u64 { 1 }\n"
        self.assertEqual(self.problems_for("crates/core/tests/helper.blood", text), [])


if __name__ == "__main__":
    unittest.main()
