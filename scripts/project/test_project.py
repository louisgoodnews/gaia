"""Unit tests for project.py: the name is read from project.toml, and the manifests must match it."""

import pathlib
import tempfile
import unittest

import project


class ProjectNameTests(unittest.TestCase):
    def read(self, text: str) -> str:
        with tempfile.TemporaryDirectory() as folder:
            config = pathlib.Path(folder) / "project.toml"
            config.write_text(text, encoding="utf-8")
            return project.project_name(config)

    def test_reads_the_name(self):
        self.assertEqual(self.read('name = "my-app"\n'), "my-app")

    def test_missing_name_is_an_error(self):
        with self.assertRaises(ValueError):
            self.read('title = "x"\n')

    def test_empty_name_is_an_error(self):
        with self.assertRaises(ValueError):
            self.read('name = "  "\n')


class ExpectedPackagesTests(unittest.TestCase):
    def test_root_and_crates_are_prefixed(self):
        self.assertEqual(
            project.expected_packages("my-app"),
            {"root": "my-app", "cli": "my-app-cli", "logging": "my-app-logging",
             "debugging": "my-app-debugging"},
        )


class MismatchTests(unittest.TestCase):
    def test_matching_names_have_no_problems(self):
        expected = project.expected_packages("my-app")
        self.assertEqual(project.mismatches(expected, dict(expected)), [])

    def test_a_stale_crate_name_is_reported(self):
        expected = project.expected_packages("my-app")
        found = dict(expected, logging="old-logging")
        problems = project.mismatches(expected, found)
        self.assertEqual(len(problems), 1)
        self.assertIn("old-logging", problems[0])

    def test_a_missing_manifest_is_reported(self):
        expected = project.expected_packages("my-app")
        found = dict(expected, cli=None)
        self.assertEqual(len(project.mismatches(expected, found)), 1)


if __name__ == "__main__":
    unittest.main()
