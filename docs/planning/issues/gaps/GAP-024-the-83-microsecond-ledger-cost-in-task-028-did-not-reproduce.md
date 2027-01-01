---
id: GAP-024
type: gap
title: "The 83 microsecond ledger cost in TASK-028 did not reproduce"
status: open
resolution: null
priority: high
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-021, TASK-028]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-024: The 83 microsecond ledger cost in TASK-028 did not reproduce

## Current state

TASK-028 reported the ledger at about 83 microseconds a frame. GAP-021 measured about 210 microseconds over three interleaved rounds. The cause is unknown: TASK-028 may have timed only the hash, or the machine differed.

## Desired state

The cause of the difference, and one measured ledger cost that the budget decision can rely on.

## Decision

Not yet decided. An agent is to decide and record the decision and its reasons here.
