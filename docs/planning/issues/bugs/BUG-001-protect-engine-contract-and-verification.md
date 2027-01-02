---
id: BUG-001
type: bug
title: "Protect engine contract and verification"
status: fixed
resolution: fixed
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
commits: [7fbffd5a5f59b903fcccd7c89869853e16ec10b7]
pull_requests: [https://github.com/louisgoodnews/gaia/pull/15]
labels: []
created: 2027-01-01
updated: 2027-01-02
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

Delivered in pull request 15, squash 7fbffd5a5f59b903fcccd7c89869853e16ec10b7. The merge gate treats the engine contract, rules, agent docs, ADRs, decisions, scripts, hooks, and the other listed policy paths as protected. A rename is checked on both the old path and the new path. An agent merge of those paths needs a coordinator confirmation for that head commit. The owner may merge them. Regression cases are in scripts/merge/test_merge_gate.py, and MERGE.md documents the rule.
