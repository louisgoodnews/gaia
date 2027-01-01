#!/usr/bin/env python3
"""Local CI. The gate every change passes before it is merged. There is no GitHub CI.

Runs the checks in order: lint, type and ownership check, Blood tests (debug and release), a debug
build of the app, then the planning, project, template, merge, source, protocol, repro and agent
scripts, and the system manifest check with their unit tests. `--fast` leaves out the slow steps,
release tests and the build. The merge gate checks
the fast set before a merge, and the full set runs when a branch is pushed (see docs/agents/MERGE.md).

Works in any console on Linux, macOS and Windows (bash, zsh, cmd, PowerShell). Each command runs
without a shell, and the Python steps run with the interpreter that started this script, so the
script never depends on `python3` or `python` being on PATH.

Usage, from anywhere in the repository:
    python3 scripts/ci/ci.py                        run every step
    python3 scripts/ci/ci.py --fast                 run every step except the slow ones
    python3 scripts/ci/ci.py --list                 list the steps
    python3 scripts/ci/ci.py --only lint,check      run only the named steps
    python3 scripts/ci/ci.py --skip build           run every step except the named ones
    python3 scripts/ci/ci.py --keep-going           run every step even after a failure
    python3 scripts/ci/ci.py --dry-run              print the commands without running them

`--only` and `--skip` take step names separated by commas, and may be repeated.
Exit status: 0 when every step that ran passed, 1 when a step failed, 2 for a usage error.

Standard library only. The Blood steps need the `blood` command on PATH.
"""

from __future__ import annotations

import argparse
import dataclasses
import pathlib
import subprocess
import sys
import time
from typing import Iterable, List, Optional, Sequence, Tuple

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "project"))
from project import project_name  # noqa: E402  (the name comes from project.toml)

ROOT = pathlib.Path(__file__).resolve().parents[2]
BLOOD = "blood"


def app_entry() -> str:
    """The entry point of the app package: its namespace, which is the project name, then `.main`."""
    return f"{project_name()}.main"


def app_output() -> str:
    """Where the debug build of the app is written. The target folder is ignored by Git."""
    return f"target/{project_name()}"


@dataclasses.dataclass(frozen=True)
class Step:
    """One named group of commands. The group stops at its first failing command."""

    name: str
    summary: str
    commands: Tuple[Tuple[str, ...], ...]


def build_steps(python: str) -> List[Step]:
    """The steps, in the order they run. `python` is the interpreter for the Python scripts."""
    return [
        Step(
            "lint",
            "blood lint: style, soundness and dead-code findings fail the run",
            ((BLOOD, "lint"),),
        ),
        Step(
            "check",
            "blood check: types and ownership over the whole workspace",
            ((BLOOD, "check"),),
        ),
        Step(
            "test",
            "blood test: every test in debug mode",
            ((BLOOD, "test"),),
        ),
        Step(
            "test-release",
            "blood test in release mode",
            ((BLOOD, "test", "--release"),),
        ),
        Step(
            "build",
            "blood build of the app in debug mode",
            ((BLOOD, "build", app_entry(), "--dev", "-o", app_output()),),
        ),
        Step(
            "planning",
            "planning files and their unit tests",
            (
                (python, "scripts/planning/planning.py", "check"),
                (python, "-m", "unittest", "discover", "-s", "scripts/planning", "-p", "test_*.py"),
            ),
        ),
        Step(
            "project",
            "project name in project.toml matches the packages, and its unit tests",
            (
                (python, "scripts/project/project.py", "check"),
                (python, "-m", "unittest", "discover", "-s", "scripts/project", "-p", "test_*.py"),
            ),
        ),
        Step(
            "deps",
            "every package dependency is a Gaia package in the workspace, and the check's unit tests",
            (
                (python, "scripts/deps/check_deps.py"),
                (python, "-m", "unittest", "discover", "-s", "scripts/deps", "-p", "test_*.py"),
            ),
        ),
        Step(
            "template",
            "template version agrees with its changelog, and the unit tests",
            (
                (python, "scripts/template/template.py", "check"),
                (python, "-m", "unittest", "discover", "-s", "scripts/template", "-p", "test_*.py"),
            ),
        ),
        Step(
            "merge",
            "merge gate rules and their unit tests",
            (
                (python, "-m", "unittest", "discover", "-s", "scripts/merge", "-p", "test_*.py"),
            ),
        ),
        Step(
            "source",
            "source checks and their unit tests",
            (
                (python, "scripts/source/check_source.py"),
                (python, "-m", "unittest", "discover", "-s", "scripts/source", "-p", "test_*.py"),
            ),
        ),
        Step(
            "protocol",
            "control protocol schemas match their lock, every CLI action has a protocol command, and the checks' unit tests",
            (
                (python, "scripts/protocol/check_schema.py"),
                (python, "scripts/protocol/check_parity.py"),
                (python, "-m", "unittest", "discover", "-s", "scripts/protocol", "-p", "test_*.py"),
            ),
        ),
        Step(
            "vk",
            "generated Vulkan bindings are current with their generator (TASK-005)",
            ((BLOOD, "run", "tools/vkgen", "--", "crates/prometheus/spec/vk.xml", "crates/prometheus", "--check"),),
        ),
        Step(
            "wayland",
            "generated Wayland client bindings are current with the vendored protocol XML (TASK-007)",
            (
                (python, "tools/wlgen/main.py", "--check"),
                (python, "-m", "unittest", "discover", "-s", "tools/wlgen", "-p", "test_*.py"),
            ),
        ),
        Step(
            "manifests",
            "system manifests under crates and app meet the contract (TASK-021)",
            ((BLOOD, "run", "tools/manifest"),),
        ),
        Step(
            "trig",
            "generated trig table is current with its generator",
            ((python, "scripts/trig/gen_trig.py", "--check"),),
        ),
        Step(
            "repro",
            "build-twice reproducibility gate and its unit tests",
            (
                (python, "-m", "unittest", "discover", "-s", "scripts/repro", "-p", "test_*.py"),
            ),
        ),
        Step(
            "agents",
            "agent script lint and their unit tests",
            (
                (python, "scripts/agents/forum.py", "lint"),
                (python, "-m", "unittest", "discover", "-s", "scripts/agents", "-p", "test_*.py"),
            ),
        ),
        Step(
            "ci",
            "unit tests of this local CI runner",
            ((python, "-m", "unittest", "discover", "-s", "scripts/ci", "-p", "test_*.py"),),
        ),
    ]


def split_names(values: Iterable[str]) -> List[str]:
    """Flattens repeated `--only a,b --only c` values into one list of names, in order."""
    names: List[str] = []
    for value in values:
        for name in value.split(","):
            name = name.strip()
            if name and name not in names:
                names.append(name)
    return names


def select_steps(steps: Sequence[Step], only: Sequence[str], skip: Sequence[str]) -> List[Step]:
    """The steps to run, in run order. Raises ValueError for a name that is not a step."""
    known = {step.name for step in steps}
    unknown = [name for name in list(only) + list(skip) if name not in known]
    if unknown:
        raise ValueError(
            "unknown step(s): " + ", ".join(unknown) + ". Known steps: " + ", ".join(sorted(known))
        )
    return [
        step
        for step in steps
        if (not only or step.name in only) and step.name not in skip
    ]


def run_command(args: Sequence[str], dry_run: bool) -> int:
    """Runs one command in the repository root and returns its exit status."""
    print("    $ " + " ".join(args), flush=True)
    if dry_run:
        return 0
    try:
        completed = subprocess.run(list(args), cwd=str(ROOT))
    except FileNotFoundError:
        if args[0] == BLOOD:
            print("    error: blood was not found on PATH. Install it: https://blood-lang.org",
                  flush=True)
        else:
            print(f"    error: could not start {args[0]}", flush=True)
        return 127
    return completed.returncode


def run_steps(
    steps: Sequence[Step],
    dry_run: bool = False,
    keep_going: bool = False,
    runner=run_command,
) -> List[Tuple[str, str, float]]:
    """Runs the steps in order. Returns (name, status, seconds) for each step, and marks the
    steps that did not run as "not run". `runner` runs one command and returns its status."""
    results: List[Tuple[str, str, float]] = []
    stopped = False
    for step in steps:
        if stopped:
            results.append((step.name, "not run", 0.0))
            continue
        print(f"\n==> {step.name}: {step.summary}", flush=True)
        started = time.monotonic()
        failed = False
        for args in step.commands:
            if runner(args, dry_run) != 0:
                failed = True
                break
        elapsed = time.monotonic() - started
        results.append((step.name, "FAILED" if failed else "passed", elapsed))
        if failed and not keep_going:
            stopped = True
    return results


def print_summary(results: Sequence[Tuple[str, str, float]]) -> None:
    width = max(len(name) for name, _, _ in results)
    print("\n== Summary")
    for name, status, seconds in results:
        timing = "" if status == "not run" else f"{seconds:7.1f}s"
        print(f"  {name:<{width}}  {status:<8} {timing}".rstrip())


SLOW_STEPS = ("test-release", "build")


def parse_args(argv: Optional[Sequence[str]]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the local CI checks. Every change must pass them before it is merged."
    )
    parser.add_argument("--list", action="store_true", help="list the steps and exit")
    parser.add_argument("--only", action="append", default=[], metavar="STEPS",
                        help="run only these steps (comma-separated, repeatable)")
    parser.add_argument("--skip", action="append", default=[], metavar="STEPS",
                        help="skip these steps (comma-separated, repeatable)")
    parser.add_argument("--fast", action="store_true",
                        help="leave out the slow steps: " + ", ".join(SLOW_STEPS))
    parser.add_argument("--keep-going", action="store_true",
                        help="run every selected step even after one fails")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the commands without running them")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    steps = build_steps(sys.executable)

    if args.list:
        width = max(len(step.name) for step in steps)
        for step in steps:
            print(f"  {step.name:<{width}}  {step.summary}")
        return 0

    try:
        skip = split_names(args.skip) + (list(SLOW_STEPS) if args.fast else [])
        selected = select_steps(steps, split_names(args.only), skip)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if not selected:
        print("error: no steps selected", file=sys.stderr)
        return 2

    print(f"Local CI in {ROOT}", flush=True)
    if args.dry_run:
        print("Dry run: the commands are printed, not run.", flush=True)
    results = run_steps(selected, dry_run=args.dry_run, keep_going=args.keep_going)
    if args.dry_run:
        return 0

    print_summary(results)
    if any(status != "passed" for _, status, _ in results):
        print("\nLocal CI failed. Fix the first failure above, then run it again.")
        return 1
    print("\nAll local CI checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
