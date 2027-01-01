---
id: GAP-003
type: gap
title: "The frame ledger cannot tell a kick fault from a motion fault"
status: resolved
resolution: delivered
priority: high
area: engine
epic: null
story: STORY-009
milestone: MS-002
blocked_by: []
blocks: [TASK-023]
relates_to: [TASK-022, TASK-023, TASK-028]
duplicate_of: null
references: [docs/engine/FRAME-LEDGER.md, docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-003: The frame ledger cannot tell a kick fault from a motion fault

## Current state

TASK-023 injected 20 faults into the M2 scene and scored a scripted query that uses only the ledger: 10 of 20, against a target of 18. The ten velocity faults, written by the kick system, are named as motion faults. Two causes:
- The ledger's state hash covers positions only (`positions_hash`). A velocity error shows up first in the position it moves.
- The ledger's system facts are declared write sets, identical in clean and faulty runs, so the kick and motion systems cannot be told apart.

## Desired state

The ledger carries enough to localise a fault to the system that caused it, for the fault kinds in TASK-023, with the target of at least 18 of 20. The choice of format change is recorded in an ADR, and TASK-023 is then re-run.

## Notes

Options to weigh are in TASK-028: a digest of velocities in the state hash, the observed writes per system, or both. The decision is the user's; the research recommends one and its cost.

## Resolution

Resolved. The digest decision (GAP-021, GAP-025) and its implementation (STORY-022, format version 2) localise the kick and motion faults: the TASK-023 fault query scores 20 of 20 on the scene, against the target of 18. The cost is in STORY-021 and is to be measured in STORY-024.
