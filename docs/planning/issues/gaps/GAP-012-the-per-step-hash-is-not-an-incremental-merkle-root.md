---
id: GAP-012
type: gap
title: "The per-step hash is not an incremental Merkle root"
status: resolved
resolution: delivered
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

## Decision

Accepted by the project owner, without review, on the research recommendation in [docs/engine/RECOMMENDATIONS-DESIGN.md](../../../engine/RECOMMENDATIONS-DESIGN.md): Keep the whole-world hash for M2. Chunk-dirty store design at M3, chunked Merkle root at M6 after measuring write density.

## Resolution

Delivered by STORY-034 (the off-path chunked Merkle root, deferred to M6 as decided).
