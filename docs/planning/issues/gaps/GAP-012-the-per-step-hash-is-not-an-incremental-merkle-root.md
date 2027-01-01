---
id: GAP-012
type: gap
title: "The per-step hash is not an incremental Merkle root"
status: open
resolution: null
priority: medium
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-019, TASK-020]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-012: The per-step hash is not an incremental Merkle root

## Current state

gaia.phoebe hashes the whole world at every step. Vision 6.3 describes an incremental Merkle state, which rollback (M6) depends on.

## Desired state

A decision on when to implement the incremental Merkle root, and whether the whole-world hash stays for the replay test.

## Notes

Rollback is M6, so this can wait for it, but the choice shapes the store in M3.
