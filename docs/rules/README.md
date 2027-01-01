# Rules

These rules apply to every contributor, human or agent. Each file covers one area.

| File                                   | Covers                                           |
|----------------------------------------|--------------------------------------------------|
| [principles.md](principles.md)         | The ten core principles. These take precedence   |
| [code.md](code.md)                     | General code quality, for any language           |
| [blood.md](blood.md)                   | Blood packages, services, errors, tests and naming |
| [planning.md](planning.md)             | Issue tracking, statuses, links, generated views |
| [git.md](git.md)                       | Branches, commits, pull requests                 |
| [testing.md](testing.md)               | What must be tested, and how                     |
| [documentation.md](documentation.md)   | ADRs, changelog, README and guides               |
| [agents.md](agents.md)                 | Extra rules for AI agents working in this repo   |
| [../agents/CONTRACT.md](../agents/CONTRACT.md) | Deploying agents: IDs, worktrees, build waves, forum |
| [../agents/ROLES.md](../agents/ROLES.md) | Agent roles: researcher, proposer, decision maker, orchestrator, implementer, reviewer, planner |

## Language

- **MUST** and **MUST NOT** mark rules that are not optional.
- **SHOULD** marks defaults. Deviate only with a reason written in the PR or item.

Each rule is enforced in one of two ways. Rules marked *(script)* fail the local gate,
`scripts/check.sh`, which must pass before every commit and every merge. The rest are enforced in
review. There is no GitHub CI: the local gate is the only automated check.

## Changing a rule

Change a rule file in a pull request, and say why in the description. A rule that changes the
architecture also needs an ADR in `docs/adr/`.
