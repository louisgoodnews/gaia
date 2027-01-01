---
id: BUG-001
type: bug
title: "Protect engine contract and verification"
status: open
resolution: null
severity: major
priority: high
story: null
task: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/1, docs/agents/MERGE.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# BUG-001: Protect engine contract and verification

## Observed behaviour

Protected engine policy and gate paths can be changed without the protected-path confirmation; renames may evade the destination-only check.

## Expected behaviour

The merge gate requires confirmation for policy and verification changes, including renamed paths.

## Steps to reproduce

1. Call is_protected on docs/engine/CONTRACT.md and scripts/deps/check_deps.py; check a file rename out of a protected path.

## Environment

- Reviewed commit: ff604c327f53a311056797a457536fc8c383d61b
- Toolchain: Blood 0.0.24 where applicable.

## Root cause

scripts/merge/merge_gate.py only lists a subset of paths and reads filename alone.

## Resolution

Proposed, pending review and the full gate: Expand exact and directory path matching, include old/new rename paths and update MERGE.md; new test_merge_gate.py cases.
