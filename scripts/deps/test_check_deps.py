"""Unit tests for check_deps.py: a third-party dependency must fail, and a Gaia one must pass."""

import pathlib
import tempfile
import unittest

import check_deps

WORKSPACE = 'Workspace {\n    members: ["app", "crates/*"],\n    toolchain: "0.0.24",\n}\n'


def package(name: str, deps: list[str]) -> str:
    entries = ", ".join(f'Dep {{ name: "{d}" }}' for d in deps)
    return f'Package {{\n    name: "{name}",\n    version: "0.1.0",\n    deps: [{entries}],\n    caps: [],\n}}\n'


class DependencyCheckTests(unittest.TestCase):
    def workspace(self, app_deps: list[str], core_deps: list[str] | None = None) -> list[str]:
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            (root / "workspace.blood").write_text(WORKSPACE, encoding="utf-8")
            (root / "app").mkdir()
            (root / "app" / "package.blood").write_text(package("gaia", app_deps), encoding="utf-8")
            (root / "crates" / "core").mkdir(parents=True)
            (root / "crates" / "core" / "package.blood").write_text(
                package("gaia.core", core_deps or []), encoding="utf-8")
            return check_deps.problems(root)

    def test_gaia_dependency_passes(self):
        self.assertEqual(self.workspace(["gaia.core"]), [])

    def test_no_dependencies_passes(self):
        self.assertEqual(self.workspace([]), [])

    def test_third_party_dependency_fails(self):
        report = self.workspace(["uint"])
        self.assertEqual(len(report), 1)
        self.assertIn("gaia depends on uint", report[0])

    def test_pkg_dependency_with_a_dotted_name_fails(self):
        self.assertEqual(len(self.workspace([], ["blas.core"])), 1)

    def test_gaia_name_that_is_not_a_member_fails(self):
        report = self.workspace(["gaia.ghost"])
        self.assertEqual(len(report), 1)
        self.assertIn("gaia.ghost", report[0])

    def test_missing_members_is_an_error(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            (root / "workspace.blood").write_text("Workspace { toolchain: \"0.0.24\" }\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                check_deps.problems(root)


if __name__ == "__main__":
    unittest.main()
