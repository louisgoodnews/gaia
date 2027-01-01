"""Unit tests for template.py: the version and the changelog must agree."""

import unittest

import template

CHANGELOG = """# Changelog

## [Unreleased]

## [0.2.0] - 2026-12-25

## [0.1.0] - 2026-12-01
"""


class ReleasedVersionsTests(unittest.TestCase):
    def test_lists_release_headings_newest_first(self):
        self.assertEqual(template.released_versions(CHANGELOG), ["0.2.0", "0.1.0"])

    def test_unreleased_is_not_a_release(self):
        self.assertEqual(template.released_versions("## [Unreleased]\n"), [])


class ProblemsTests(unittest.TestCase):
    def test_matching_version_has_no_problems(self):
        self.assertEqual(template.problems("0.2.0", CHANGELOG), [])

    def test_version_behind_the_changelog_is_reported(self):
        found = template.problems("0.1.0", CHANGELOG)
        self.assertEqual(len(found), 1)
        self.assertIn("0.2.0", found[0])

    def test_version_that_is_not_semver_is_reported(self):
        self.assertEqual(len(template.problems("0.2", CHANGELOG)), 1)

    def test_changelog_without_a_release_is_reported(self):
        self.assertEqual(len(template.problems("0.2.0", "## [Unreleased]\n")), 1)


if __name__ == "__main__":
    unittest.main()
