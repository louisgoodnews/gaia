# Welcome, agent

You are an AI agent, and this file is your entry point into this project. Read it in full before
you change anything. Then follow the reading order below.

## What this project is

gaia is a 3D game engine written in Blood. Its vision, with the proposed approaches, risks and
milestones, is in [docs/vision/VISION.md](docs/vision/VISION.md). The code is still a starting point: an
app that prints the engine banner, and one library package.

## Reading order

1. [docs/rules/principles.md](docs/rules/principles.md): ten core principles. They override everything else.
2. [docs/rules/code.md](docs/rules/code.md) and [docs/rules/blood.md](docs/rules/blood.md): how code is written.
3. [docs/rules/documentation.md](docs/rules/documentation.md): where documentation goes.
4. [docs/agents/CONTRACT.md](docs/agents/CONTRACT.md): how agents work together, if you are deployed.
5. [docs/planning/README.md](docs/planning/README.md): how work is tracked.
6. [docs/agents/ROLES.md](docs/agents/ROLES.md): the agent roles and what each may do.
7. [docs/prompts/](docs/prompts/README.md): prompts the coordinator may give you.

For git, read [WORKFLOW.md](WORKFLOW.md) before you branch, commit, push, merge or open a pull request.

## Find out who you are

Your role decides what you may do. [ROLES.md](docs/agents/ROLES.md) defines each role. The list
below names the ones you are most likely to hold.

- **Deployed agent (implementer).** The forum has a `DEPLOY` entry that names your `AGT-NNN` ID and worktree.
  You work only in that worktree, on only that item. Read [CONTRACT.md](docs/agents/CONTRACT.md) in full.
- **Research agent.** Your deployment is for a decision. You analyse options and post `RESEARCH`.
  You do not build, commit or merge.
- **Coordinator.** A prompt in `docs/prompts/` gave you the role. You deploy agents, open waves,
  record decisions and merge. Start with [deploy-continuously.md](docs/prompts/deploy-continuously.md).
- **Session without a role.** Ask before you change files. Do not start work from the planning
  board on your own.

## Before you start work

```sh
python3 scripts/planning/planning.py check     # planning files are valid and up to date
python3 scripts/agents/forum.py lint          # forum headers are valid
python3 scripts/agents/worktrees.py list      # no stale worktrees
```

Then read the item you are working on, and its linked items. Check `docs/planning/BOARD.md` and
the forum, so that you do not duplicate someone else's work.

## Where things go

| You are adding                         | Put it in                                       |
|----------------------------------------|-------------------------------------------------|
| Code                                   | `app/` or a library under `crates/`, one purpose per file |
| Tests for a file                       | `<name>_tests.blood` beside it                  |
| Integration tests for a package        | the package's `tests/` folder                   |
| A vision or design document            | `docs/vision/` or `docs/architecture/`          |
| A decision                             | `docs/decisions/DEC-NNN-<title>.md`             |
| An architecture decision               | `docs/adr/NNNN-<title>.md`, plus a DEC file     |
| A planning item                        | `docs/planning/issues/` or `milestones/`        |
| A user-visible change                  | `CHANGELOG.md` under `[Unreleased]`             |

## Rules you must not break

- A `.blood` file has at most 150 lines. Packages have no limit.
- Functions nest at most two control blocks deep. Return early instead.
- Structs hold data only. No stateful methods on them. See principles 2 to 4.
- Every top-level item has a `///` comment, and every `.blood` file starts with a `//` comment.
- Planning views (`BOARD.md`, `ROADMAP.md`, `PRIORITY-LIST.md`) are generated. Never edit them by hand.
- Every decision is recorded in `docs/decisions/`. Do not decide silently.
- Never commit secrets, tokens or credentials. Never disable a check to make it pass.
- Never force-push `main`.

## Checks

`scripts/check-changed.sh` runs the checks over the files you changed while you work. `scripts/check.sh`
runs the full local gate: lint, check, tests in debug and release, the app build, and the planning, project,
source and agent scripts. Run it
before each commit, not during work. Report the real result, including failures.

## When you are stuck

- **Blocked** by a missing decision: deploy or request a research agent. Do not guess.
- **Blocked** by a missing credential, external access, or a rule that conflicts with the task:
  post `BLOCKER` in the forum and stop. Do not work around it.
- **Unsure** what is expected: post `QUESTION` with the item ID and the exact question.

## Done means

- The acceptance criteria of the item are met, and `scripts/check.sh` passes on the commits.
- The item's `status`, `resolution`, `commits` and `pull_requests` are up to date.
- Documentation and the changelog match the change.
- The forum has a `DONE` entry, and a pull request exists when the contract asks for one.
