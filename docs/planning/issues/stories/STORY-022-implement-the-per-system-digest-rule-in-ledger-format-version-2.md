---
id: STORY-022
type: story
title: "Implement the per-system digest rule in ledger format version 2"
status: done
resolution: completed
priority: high
epic: EPIC-009
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-025, GAP-021, TASK-028]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-022: Implement the per-system digest rule in ledger format version 2

## Summary

Implement the decided digest rule: one digest per system, taken at the end of each system's step, with attribution to the first system in step order whose digest differs. Bump the ledger format to version 2.

## Acceptance criteria

- [x] Each system fact records a digest of the values that system wrote in its step, and FORMAT_VERSION is 2.
- [x] A test with two systems writing one component attributes the fault to the correct system.
- [x] The TASK-023 fault query scores 20 of 20 on the scene, with the layout in docs/engine/FRAME-LEDGER.md updated.

The GitHub review follow-up (#8) adds a same-write-count value-replacement regression to the two-writer fixture. It preserves the engine-owned digest boundaries and canonical v3 state hash.
