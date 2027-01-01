# Start a new project from this template

Goal: turn this template into the repository of a new project, with its rules, planning, agent
tooling and checks kept, and its example code and planning history replaced.

## Prerequisites

- Rust, with the toolchain in `rust-toolchain.toml` (`rustup` installs it).
- Python 3.11 or later, for the planning, source, agent, project and template scripts. They use only
  the standard library.
- Git, and a GitHub account if the project will live there.

## 0. Or generate it

`scripts/generate/generate.py` does steps 1 and 2 for you. It runs on Linux, macOS and Windows with
Python 3.11 or later, and it needs Git. It copies this template's tracked files into a new folder,
renames the project, resets the template's README and changelog, starts a Git repository on `main` with
the pre-push hook enabled, and commits the result:

```sh
python3 scripts/generate/generate.py ../my-project --name my-project --check
```

`--name` defaults to the folder name. `--check` formats the project and runs the fast checks, which
needs Rust. `--no-commit` leaves the files staged, and `--no-git` skips the repository. Without `--from`,
the script uses this checkout, or clones the template from GitHub when it is run from elsewhere. Then
continue at step 3, or read on for what the generator changes.

## 1. Create the repository

Either click **Use this template** on GitHub, or clone this repository into a new folder and
remove its history:

```sh
git clone https://github.com/louisgoodnews/agentic-starter-for-rust.git my-project
cd my-project
rm -rf .git && git init -b main
```

## 2. Rename the package

Set the project name once, in `project.toml`. The scripts read it from there, so they follow the
rename without edits. The `scripts/project/project.py` check tells you when a manifest still has the
old name.

```sh
# edit project.toml: name = "my-project"
python3 scripts/project/project.py check
```

Then, in the root `Cargo.toml`, set `name`, `description` and, if they differ, `license` and `readme`.

The three crates in `crates/` carry the template's name as a prefix: `gaia-cli`,
`-logging` and `-debugging`. The check expects them to be `<name>-cli`, `<name>-logging` and
`<name>-debugging`. To rename them, change all of these together:

- the `name` in each crate's `Cargo.toml`, the path dependencies between the crates, and the root
  `Cargo.toml` dependency on the cli crate;
- the `use` paths that name the crates: `src/lib.rs`, `src/main.rs`, `tests/`, and the `src/` of
  each crate under `crates/`;
- the folder names under `docs/src/`. There is one folder for the root package, `docs/src/<name>`,
  and one for each crate, `docs/src/<name>_<crate>`. In both, replace `-` with `_`. Rename all four.
  `scripts/source/check_source.py` builds the expected page path from the source path, so a folder
  left behind fails the source check.

Then run `cargo build` once so that `Cargo.lock` is regenerated, and `cargo fmt --all`. A shorter
name lets rustfmt join imports that were wrapped for the old name, and the format check fails until
you format.

## 3. Replace the template's planning history

The template ships with no planning items, decisions, ADRs or agent logs, so there is nothing to
delete. Start your planning and decision records from the templates. Then regenerate the views:

```sh
python3 scripts/planning/planning.py generate
python3 scripts/planning/planning.py check
```

Never edit `BOARD.md`, `ROADMAP.md` or `PRIORITY-LIST.md` by hand.

Record the build directory your project uses as its first decision, in `docs/decisions/`, and keep
or change `CARGO_TARGET_DIR` to match.

## 4. Replace the project's own documents

- `README.md`: the template's README describes the template. Replace it with your project's
  description, keeping the build and check commands that still apply, and the project layout.
- `WELCOME.md`: replace "What this project is" and the reading order if you change any rule.
- `CHANGELOG.md`: the project's own changes. It ships with an empty `[Unreleased]` section for you
  to fill. Keep `TEMPLATE_VERSION` and `TEMPLATE_CHANGELOG.md` as they are: they record the template
  version you started from.
- `LICENSE-MIT`: set the copyright holder. `LICENSE-APACHE` needs no change.
- `docs/src/`: delete the reference pages of the code you removed, and add pages for your code.
  Every top-level item in a crate's `src/` tree needs a page.

## 5. Replace the example code

The template's binary only prints a greeting. Replace `src/`, `crates/`, `tests/`, `benches/` and
`examples/` with your project's code. Keep the rules that apply to it: a 150-line limit on each
`.rs` file, a `///` comment on every top-level item, and tests in each module's `tests/` directory.
See [code.md](../rules/code.md), [rust.md](../rules/rust.md) and [testing.md](../rules/testing.md).

## 6. Check the result

```sh
scripts/check.sh
```

On Windows, run `scripts/check.ps1` from PowerShell, or `scripts/check.sh` from Git Bash. The check
runs formatting, clippy, the Rust tests in debug and release, the feature matrix, the planning and
source checks, and the script tests.
It must pass before your first commit.

Then record the project's first decision, and make the first commit.

## What to keep in every project

- The rules in `docs/rules/`, unless the project decides otherwise in an ADR.
- The planning system, with its templates in `docs/planning/templates/`.
- `scripts/check.sh`, `scripts/check.ps1` and `scripts/ci/`: the local gate. The merge gate checks its fast
  profile, and the full profile runs at push through `.githooks/pre-push`. Enable the hook once per clone:
  `git config core.hooksPath .githooks`.
  There is no GitHub CI workflow.
- The agent contract in `docs/agents/CONTRACT.md`, if agents will work on the project.
- `project.toml`, and the `scripts/project/` and `scripts/template/` checks. Keep them in step with
  the name and the template version.
- `TEMPLATE_VERSION` and `TEMPLATE_CHANGELOG.md`, as the record of the template you started from.
