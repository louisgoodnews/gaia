# gaia

A 3D game engine written in [Blood](https://github.com/anomalyco/blood). The vision for the engine, its
proposed approaches and its milestones are in [docs/vision/VISION.md](docs/vision/VISION.md).

The repository was generated from the [agentic starter for Rust](https://github.com/louisgoodnews/agentic-starter-for-rust)
version 0.2.0, and its Rust code was then replaced with Blood. Its layout, rules, planning and agent
process are in [WELCOME.md](WELCOME.md).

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

The gate is the only automated check. Enable the pre-push hook once per clone with
`git config core.hooksPath .githooks`.
