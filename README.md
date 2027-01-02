# gaia

A 3D game engine written in [Blood](https://github.com/anomalyco/blood). The vision for the engine, its
proposed approaches and its milestones are in [docs/vision/VISION.md](docs/vision/VISION.md).

The repository was generated from the [agentic starter for Rust](https://github.com/louisgoodnews/agentic-starter-for-rust)
version 0.2.0, and its Rust code was then replaced with Blood. Its layout, rules, planning and agent
process are in [WELCOME.md](WELCOME.md).

## Status

M1 (Decide) is done. Blood is pinned, the language features the vision relies on are checked, the open
decisions are closed, and the baseline speed of one small scene is measured. The milestone is recorded in
[docs/planning/milestones/MS-001-m1-decide.md](docs/planning/milestones/MS-001-m1-decide.md).

The next milestone is M2, Replay. The open work is in [docs/planning/ROADMAP.md](docs/planning/ROADMAP.md).

Known limits:

- The Vulkan smoke test runs on Mesa's software driver (lavapipe). The run on an NVIDIA driver is still open (TASK-006).
- The performance figures come from one unpinned container, so they compare variants, not machines.

## Layout

| Path          | What it holds                                                         |
|---------------|-----------------------------------------------------------------------|
| `workspace.blood` | The members of the Blood workspace                                |
| `app/`        | The `gaia` app: its entry point and the command it runs               |
| `crates/`     | Library packages, one folder each (see [crates/README.md](crates/README.md)) |
| `docs/`       | Rules, the agent contract, planning, decisions, the vision             |
| `scripts/`    | The local gate and the planning, source, agent, project and template scripts |
| `project.toml`| The project name, read by the scripts                                  |

## Commands

The Blood toolchain is pinned in `workspace.blood`. Install it from https://blood-lang.org, or with
`blood toolchain install <version>` once it is on the PATH.

```sh
scripts/check.sh --fast     # the fast local checks: lint, check, tests and the script checks
scripts/check.sh            # the full local gate: the fast checks, release tests and the app build
scripts/check-changed.sh    # the checks for the files you changed, for use while you work
blood run gaia.main         # runs the app
```

On Windows, run `scripts/check.ps1` from PowerShell instead.

The same full gate is configured for hosted verification in GitHub Actions (GAP-034; see
[merge rules](docs/agents/MERGE.md) for activation and proof requirements). Enable the local
pre-push hook once per clone with
`git config core.hooksPath .githooks`.
