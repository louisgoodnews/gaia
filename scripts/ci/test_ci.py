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
            ["lint", "check", "test", "test-release", "build",
             "planning", "project", "deps", "template", "merge", "source", "protocol", "vk", "wayland", "manifests", "trig",
             "repro", "agents", "ci"],
        )

    def test_python_steps_use_the_given_interpreter(self):
        for step in self.steps:
            for args in step.commands:
                if args[0] != ci.BLOOD:
                    self.assertEqual(args[0], PYTHON, msg=f"{step.name}: {args}")

    def test_blood_steps_use_the_blood_command(self):
        blood_steps = {step.name for step in self.steps
                       if any(args[0] == ci.BLOOD for args in step.commands)}
        self.assertEqual(blood_steps, {"lint", "check", "test", "test-release", "build", "vk", "manifests"})

    def test_wayland_generator_script_exists(self):
        wayland = next(step for step in self.steps if step.name == "wayland")
        script = wayland.commands[0][1]
        self.assertEqual(script, "tools/wlgen/main.py")
        self.assertTrue((ci.ROOT / script).is_file())

    def test_build_uses_the_project_entry_and_output(self):
        build = next(step for step in self.steps if step.name == "build")
        self.assertEqual(build.commands[0][2], "gaia.main")
        self.assertEqual(build.commands[0][-1], "target/gaia")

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
        self.assertEqual(ci.SLOW_STEPS, ("test-release", "build"))
        self.assertIn("test", names)
        self.assertIn("repro", names)
        self.assertFalse(set(ci.SLOW_STEPS) & set(names))

    def test_no_filters_selects_every_step(self):
        self.assertEqual(ci.select_steps(self.steps, [], []), self.steps)

    def test_only_keeps_ci_order_not_argument_order(self):
        chosen = ci.select_steps(self.steps, ["agents", "lint"], [])
        self.assertEqual([step.name for step in chosen], ["lint", "agents"])

    def test_skip_removes_named_steps(self):
        chosen = ci.select_steps(self.steps, [], ["test-release"])
        self.assertNotIn("test-release", [step.name for step in chosen])
        self.assertEqual(len(chosen), len(self.steps) - 1)

    def test_unknown_name_is_an_error_that_lists_known_steps(self):
        with self.assertRaises(ValueError) as raised:
            ci.select_steps(self.steps, ["chek"], [])
        self.assertIn("chek", str(raised.exception))
        self.assertIn("check", str(raised.exception))

    def test_split_names_handles_commas_repeats_and_spaces(self):
        self.assertEqual(
            ci.split_names(["lint, check", "check,agents", ""]),
            ["lint", "check", "agents"],
        )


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
            return 1 if args[1] == "check" else 0

        with redirect_stdout(io.StringIO()):
            results = ci.run_steps(self.steps, runner=runner)
        self.assertEqual([status for _, status, _ in results],
                         ["passed", "FAILED", "not run"])
        self.assertNotIn("test", calls)

    def test_keep_going_runs_every_step_after_a_failure(self):
        def runner(args, dry_run):
            return 1 if args[1] == "check" else 0

        with redirect_stdout(io.StringIO()):
            results = ci.run_steps(self.steps, keep_going=True, runner=runner)
        self.assertEqual([status for _, status, _ in results],
                         ["passed", "FAILED", "passed"])

    def test_a_step_stops_at_its_first_failing_command(self):
        commands_seen = []
        step = ci.Step("two", "two commands",
                       ((ci.BLOOD, "check"), (ci.BLOOD, "test")))

        def runner(args, dry_run):
            commands_seen.append(args)
            return 1

        with redirect_stdout(io.StringIO()):
            ci.run_steps([step], runner=runner)
        self.assertEqual(commands_seen, [(ci.BLOOD, "check")])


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
