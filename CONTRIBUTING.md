# Contributing

Thank you for working on this project. The rules are in [docs/rules/](docs/rules/README.md). Read
[principles.md](docs/rules/principles.md) first, since its ten principles override the others.

## Getting set up

- Install the Blood toolchain named by the pin in `workspace.blood`, from https://blood-lang.org. The
  gate fails with a clear message if `blood` is not on the PATH.
- Python 3 is needed for the local gate and the planning, source and agent scripts. They use only
  the standard library.
- Run `scripts/check.sh` once to confirm the checkout is healthy.

## Making a change

1. Find or create a planning item in `docs/planning/`. See [planning.md](docs/rules/planning.md).
2. Branch from the latest `main`: `<type>/<short-description>`. See [git.md](docs/rules/git.md).
3. Make the change, with tests and documentation as [testing.md](docs/rules/testing.md) and
   [documentation.md](docs/rules/documentation.md) require.
4. Run `python3 scripts/planning/planning.py generate` if you changed a planning item.
5. While working, run `scripts/check-changed.sh` over your changes. Before each commit, run
   `scripts/check.sh`. It must pass.
6. Open a pull request. Describe what changed and why, and link the planning item.
7. Merge through `scripts/merge/merge_gate.py`, which checks the fast local checks on the PR's tip
   commit, as [docs/agents/MERGE.md](docs/agents/MERGE.md) describes. The full check runs at push. There
   is no GitHub CI, so the local checks are the check.

Branching, committing, pushing and pull requests are covered in detail in [WORKFLOW.md](WORKFLOW.md).
Agents follow it too.

## Decisions

If your change makes a decision that affects the project, record it in `docs/decisions/`. An
architectural decision also needs an ADR in `docs/adr/`. See [docs/decisions/README.md](docs/decisions/README.md).

## Working with AI agents

If you are an agent, start with [WELCOME.md](WELCOME.md). If you direct agents, see
[docs/agents/CONTRACT.md](docs/agents/CONTRACT.md) and [docs/prompts/](docs/prompts/README.md).
The roles an agent can hold, and what each may do, are in [docs/agents/ROLES.md](docs/agents/ROLES.md).
