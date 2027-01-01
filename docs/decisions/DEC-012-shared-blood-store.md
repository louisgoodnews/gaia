# DEC-012: Shared Blood store for the M4 deployment

- **Status:** accepted
- **Date:** 2027-01-01
- **Decided by:** COORD
- **Research:** [CONTRACT.md](../agents/CONTRACT.md) section 6, which already names the user cache as the one shared store. No separate research agent: the contract leaves no open choice once the deployment uses that default.
- **Items affected:** MS-004
- **ADR:** none

## Question

Which Blood store do the M4 agents build against, so that every worktree shares one cache?

## Options

1. **Default user cache.** Leave `BLOOD_DB` unset. Blood uses `~/.cache/blood`, which every worktree on this machine already shares.
2. **A deployment-specific directory.** Set `BLOOD_DB` to a path recorded here. Each agent must export it, and a missed export builds against a different cache.

## Decision

Option 1. Agents do not set `BLOOD_DB`.

## Rationale

The contract says all worktrees of a deployment build against one store, and that Blood's user cache is that store unless a decision names another. A second path would diverge as soon as one agent forgot the variable. The default is already shared, and it is not committed.

## Consequences

- M4 agents (AGT-001, AGT-002, AGT-003, and any later agent in this deployment) build with `BLOOD_DB` unset.
- Builds still happen only inside an open wave, one agent at a time.
- A later deployment that needs a different store supersedes this decision.
