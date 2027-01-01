---
id: BUG-002
type: bug
title: "Keep unmerged worktree commits"
status: fixed
resolution: fixed
severity: critical
priority: high
story: null
task: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/5, docs/agents/MERGE.md, scripts/agents/worktrees.py]
commits: [c392b49]
pull_requests: [https://github.com/louisgoodnews/gaia/pull/16]
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# BUG-002: Keep unmerged worktree commits

## Observed behaviour

A clean branch with commits after an older squash-merged PR may be force-deleted.

## Expected behaviour

Delete a branch only when its current head is verified as delivered into the selected base.

## Steps to reproduce

1. Create a branch, merge a PR, make another commit and run worktrees.py remove-merged --dry-run.

## Environment

- Reviewed commit: ff604c327f53a311056797a457536fc8c383d61b
- Toolchain: Blood 0.0.24 where applicable.

## Root cause

Merged PR lookup matched branch name alone instead of head SHA, repository and base.

## Resolution

Implemented in proposed PR #16: Require exact current head, same repository, matching base and reachable merge commit; recheck tip and preserve branch on uncertainty. Regression tests in scripts/agents/test_worktrees.py.

The full pre-push hook also exposed Git environment leakage into temporary fixture repositories. Worktree Git/gh invocations now clear Git-specific repository variables so `cwd` is authoritative, and fixtures clear the hook environment before creating temporary repositories.
