# Template changelog

The changes to this template, the base that every project built from it starts from. A project
keeps its own changes in its own `CHANGELOG.md`.

`TEMPLATE_VERSION` holds the version of the template as MAJOR.MINOR.PATCH, and the newest release
heading below must match it. `python3 scripts/template/template.py check` enforces that, and the
local gate runs it.

Releasing: add the changes under `## [Unreleased]`, then move them under a new heading
`## [x.y.z] - YYYY-MM-DD`, set `TEMPLATE_VERSION` to the same version, and run the check.

A change that makes an existing project fail the gate is a minor version bump before 1.0.0, and a
major bump after it. The heading says what the project must change to pass.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- `scripts/generate/generate.py`, a generator that creates a new project from the template on Linux,
  macOS and Windows. It copies the tracked files, renames the project, resets the README and changelog,
  starts a Git repository with the pre-push hook, and can run the fast checks. It needs Python 3.11 or
  later and Git, and it uses only the standard library.

### Changed

- The local checks have two profiles. `scripts/check.sh --fast` (and `ci.py --fast`) runs every check
  except release tests and the feature matrix. The merge gate records the fast profile, and a commit
  must pass it. The full check runs when a branch is pushed, through `.githooks/pre-push`, which is
  enabled per clone with `git config core.hooksPath .githooks`. A merge may carry several commits.

## [0.2.0] - 2026-12-25

### Added

- `TEMPLATE_VERSION` and this changelog, with a check that the two agree (`scripts/template`).
- A check that every `.rs` file starts with a `//!` comment. Projects built from the template must
  add one to each file. Test modules name the module under test.
- A check that no inherent `impl` block has a `&mut self` method (principle 4). Projects must
  write such behaviour as a free function that takes the struct.
- `project.toml`: the project name, read by the scripts. Projects must rename the Cargo manifests
  to match, and `scripts/project/project.py check` says which ones differ.
- A merge gate, `scripts/merge/merge_gate.py`, the only way a pull request reaches `main`. It
  refuses a merge unless the local gate passed on the head commit. Agents merge their own PRs with
  it. A change to a protected path also needs the orchestrator's confirmation, recorded in the forum
  for the head commit. No reviewer approval is needed. The rules are in `docs/agents/MERGE.md`.
- The template's own decision records and ADRs were removed, so a new project starts with none.
- A README for the template and for each standard crate, and a `[Unreleased]` section in the
  project changelog.

### Changed

- `Reloads::gate` and `EventFields::put` in the logging crate are free functions, not methods.
- `scripts/agents/worktrees.py remove-merged` removes a branch merged by ancestry only when the
  forum has a `DONE` entry for its worktree. Before, it removed the worktree of an agent that had
  deployed but not yet committed.
- The new-project guide covers `project.toml`, `cargo fmt` after the rename, and the root package's
  `docs/src` folder.

## [0.1.0] - 2026-12-02

### Added

- The template: the rules, planning system, agent contract and scripts, and the three standard
  crates (`cli`, `logging`, `debugging`) with example code.
