---
id: GAP-021
type: gap
title: "Choose the ledger fault-localisation format and the frame budget"
status: open
resolution: null
priority: high
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: [GAP-003]
relates_to: [GAP-003, GAP-010, TASK-028, TASK-023]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-021: Choose the ledger fault-localisation format and the frame budget

## Current state

TASK-028 (docs/engine/LEDGER-FAULT-LOCALISATION.md) recommends option C, a per-system value digest: it scores 20 of 20 on the TASK-023 fault set, against 10 for the current ledger, at 16 more bytes per frame and no measurable time cost. Adopting it changes the ledger format to version 2. Separately, the ledger already exceeds the 5 percent frame-time budget on the M2 scene, at about 83 microseconds per frame against about 6 for the systems.

## Desired state

A recorded decision on two questions:
1. Whether to adopt option C, or another option from TASK-028, and the format version that goes with it.
2. How to handle the frame-time overrun: accept it for now, make the state hash incremental, or sample the hash.

## Decision

Not yet decided. An agent is to decide, from the TASK-028 measurements, and record the decision and its reasons here. The decision is not to be implemented in this gap.

## Notes

The project owner has asked for the decision to be made by an agent. The agent must state which measurements it relied on and what remains unmeasured (the incremental hash is not measured; the value-replacing fault is argued, not run).
