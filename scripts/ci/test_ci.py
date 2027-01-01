"""Unit tests for scripts/ci/ci.py. Run with: python3 scripts/ci/ci.py (it runs these too)."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

import ci

PYTHON = "/usr/bin/python-under-test"


class BuildStepsTest(unittest.TestCase):
    def setUp(self):
        self.steps = ci.build_steps(PYTHON)

    def test_step_names_are_unique_and_in_ci_order(self):
        names = [step.name for step in self.steps]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(
            names,
            ["format", "clippy", "test", "test-release", "feature-matrix",
             "planning", "project", "template", "merge", "source", "agents", "generate", "ci"],
        )

    def test_python_steps_use_the_given_interpreter(self):
        for step in self.steps:
            for args in step.commands:
                if args[0] != "cargo":
                    self.assertEqual(args[0], PYTHON, msg=f"{step.name}: {args}")

    def test_every_script_and_folder_a_step_names_exists(self):
        # A renamed or deleted script must fail here, not in the middle of a run.
        for step in self.steps:
            for args in step.commands:
                for arg in args:
                    if arg.startswith("scripts/"):
                        self.assertTrue((ci.ROOT / arg).exists(), msg=f"{step.name}: {arg}")


class SelectStepsTest(unittest.TestCase):
    def setUp(self):
        self.steps = ci.build_steps(PYTHON)

    def test_fast_leaves_out_exactly_the_slow_steps(self):
        names = [step.name for step in ci.select_steps(self.steps, [], list(ci.SLOW_STEPS))]
        self.assertEqual(ci.SLOW_STEPS, ("test-release", "feature-matrix"))
        self.assertIn("test", names)
        self.assertFalse(set(ci.SLOW_STEPS) & set(names))

    def test_no_filters_selects_every_step(self):
        self.assertEqual(ci.select_steps(self.steps, [], []), self.steps)

    def test_only_keeps_ci_order_not_argument_order(self):
        chosen = ci.select_steps(self.steps, ["agents", "format"], [])
        self.assertEqual([step.name for step in chosen], ["format", "agents"])

    def test_skip_removes_named_steps(self):
        chosen = ci.select_steps(self.steps, [], ["test-release"])
        self.assertNotIn("test-release", [step.name for step in chosen])
        self.assertEqual(len(chosen), len(self.steps) - 1)

    def test_unknown_name_is_an_error_that_lists_known_steps(self):
        with self.assertRaises(ValueError) as raised:
            ci.select_steps(self.steps, ["clipy"], [])
        self.assertIn("clipy", str(raised.exception))
        self.assertIn("clippy", str(raised.exception))

    def test_split_names_handles_commas_repeats_and_spaces(self):
        self.assertEqual(
            ci.split_names(["format, clippy", "clippy,agents", ""]),
            ["format", "clippy", "agents"],
        )


class CommandEnvTest(unittest.TestCase):
    def test_cargo_gets_warnings_as_errors(self):
        env = ci.command_env(["cargo", "test"], base={})
        self.assertEqual(env["RUSTFLAGS"], "-D warnings")

    def test_existing_rustflags_are_kept_and_not_duplicated(self):
        env = ci.command_env(["cargo", "test"], base={"RUSTFLAGS": "-C target-cpu=native"})
        self.assertEqual(env["RUSTFLAGS"], "-C target-cpu=native -D warnings")
        again = ci.command_env(["cargo", "test"], base={"RUSTFLAGS": env["RUSTFLAGS"]})
        self.assertEqual(again["RUSTFLAGS"], env["RUSTFLAGS"])

    def test_python_commands_do_not_get_rustflags(self):
        env = ci.command_env([PYTHON, "scripts/source/check_source.py"], base={})
        self.assertNotIn("RUSTFLAGS", env)


class RunStepsTest(unittest.TestCase):
    def setUp(self):
        self.steps = ci.build_steps(PYTHON)[:3]

    def test_dry_run_never_starts_a_process(self):
        with mock.patch.object(ci.subprocess, "run") as run, redirect_stdout(io.StringIO()):
            results = ci.run_steps(self.steps, dry_run=True)
        run.assert_not_called()
        self.assertEqual([status for _, status, _ in results], ["passed"] * 3)

    def test_stops_at_the_first_failing_step(self):
        calls = []

        def runner(args, dry_run):
            calls.append(args[1])
            return 1 if args[1] == "clippy" else 0

        with redirect_stdout(io.StringIO()):
            results = ci.run_steps(self.steps, runner=runner)
        self.assertEqual([status for _, status, _ in results],
                         ["passed", "FAILED", "not run"])
        self.assertNotIn("test", calls)

    def test_keep_going_runs_every_step_after_a_failure(self):
        def runner(args, dry_run):
            return 1 if args[1] == "clippy" else 0

        with redirect_stdout(io.StringIO()):
            results = ci.run_steps(self.steps, keep_going=True, runner=runner)
        self.assertEqual([status for _, status, _ in results],
                         ["passed", "FAILED", "passed"])

    def test_a_step_stops_at_its_first_failing_command(self):
        commands_seen = []
        step = ci.Step("two", "two commands",
                       (("cargo", "check", "a"), ("cargo", "check", "b")))

        def runner(args, dry_run):
            commands_seen.append(args)
            return 1

        with redirect_stdout(io.StringIO()):
            ci.run_steps([step], runner=runner)
        self.assertEqual(commands_seen, [("cargo", "check", "a")])


class MainTest(unittest.TestCase):
    def test_list_prints_every_step_and_exits_zero(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = ci.main(["--list"])
        self.assertEqual(code, 0)
        for step in ci.build_steps(PYTHON):
            self.assertIn(step.name, out.getvalue())

    def test_unknown_step_is_a_usage_error(self):
        with redirect_stdout(io.StringIO()), mock.patch("sys.stderr", new=io.StringIO()):
            self.assertEqual(ci.main(["--only", "nope"]), 2)

    def test_dry_run_exits_zero_without_running(self):
        with mock.patch.object(ci.subprocess, "run") as run, redirect_stdout(io.StringIO()):
            self.assertEqual(ci.main(["--dry-run"]), 0)
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
