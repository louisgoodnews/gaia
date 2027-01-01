"""Unit tests for project.py: the name is read from project.toml, and the packages must match it."""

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


class PackageLayoutTests(unittest.TestCase):
    def make_root(self, libraries, manifests):
        """A temporary root with crates/<library> folders, and a package.blood name for each
        folder that is listed in `manifests`."""
        root = pathlib.Path(tempfile.mkdtemp())
        for library in libraries:
            (root / "crates" / library).mkdir(parents=True)
        for folder, name in manifests.items():
            (root / folder).mkdir(parents=True, exist_ok=True)
            (root / folder / "package.blood").write_text(
                f'Package {{\n    name: "{name}"\n}}\n', encoding="utf-8")
        return root

    def test_app_is_the_project_and_libraries_are_dotted(self):
        self.assertEqual(
            project.expected_packages("my-app", self.make_root([], {})),
            {"app": "my-app"},
        )
        root = self.make_root(["core", "render"], {})
        self.assertEqual(
            project.expected_packages("my-app", root),
            {"app": "my-app", "crates/core": "my-app.core", "crates/render": "my-app.render"},
        )

    def test_found_names_come_from_each_package_blood(self):
        root = self.make_root(["core"], {"app": "my-app", "crates/core": "my-app.core"})
        self.assertEqual(
            project.found_packages(root),
            {"app": "my-app", "crates/core": "my-app.core"},
        )

    def test_a_package_without_a_manifest_is_found_as_none(self):
        root = self.make_root(["core"], {"app": "my-app"})
        self.assertIsNone(project.found_packages(root)["crates/core"])


class MismatchTests(unittest.TestCase):
    def test_matching_names_have_no_problems(self):
        expected = {"app": "my-app", "crates/core": "my-app.core"}
        self.assertEqual(project.mismatches(expected, dict(expected)), [])

    def test_a_stale_library_name_is_reported(self):
        expected = {"app": "my-app", "crates/core": "my-app.core"}
        found = dict(expected, **{"crates/core": "old.core"})
        problems = project.mismatches(expected, found)
        self.assertEqual(len(problems), 1)
        self.assertIn("old.core", problems[0])

    def test_a_missing_manifest_is_reported(self):
        expected = {"app": "my-app", "crates/core": "my-app.core"}
        found = dict(expected, **{"crates/core": None})
        self.assertEqual(len(project.mismatches(expected, found)), 1)


if __name__ == "__main__":
    unittest.main()
