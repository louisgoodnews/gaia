---
id: BUG-003
type: bug
title: "Reject invalid ledger frame sequences"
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
references: [https://github.com/louisgoodnews/gaia/issues/3, docs/engine/FRAME-LEDGER.md, crates/ledger/verify.blood]
commits: []
pull_requests: [https://github.com/louisgoodnews/gaia/pull/17]
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# BUG-003: Reject invalid ledger frame sequences

## Observed behaviour

A correctly hashed record can still contain duplicate or skipped frame numbers, or no frames.

## Expected behaviour

Every sealed record must contain a consecutive nonempty bounded batch, with a representable exclusive end. Appending a wrong frame must leave the ledger unchanged.

## Steps to reproduce

1. Seal a record with frames 0, 2, 2; verify_chain reports Intact on the reviewed version.

## Environment

- Reviewed commit: ff604c327f53a311056797a457536fc8c383d61b
- Toolchain: Blood 0.0.24 where applicable.

## Root cause

The hash and record boundary are checked, but internal frame numbering is not.

## Resolution

Implemented in proposed PR #17: Validate append continuity with AppendError and record batch shape during verification. Regression cases in crates/ledger/chain_tests.blood; callers propagate the typed refusal.
