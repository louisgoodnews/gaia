---
id: GAP-025
type: gap
title: "Per-component digests are untested with two writers on one component"
status: open
resolution: null
priority: high
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-021, GAP-003, TASK-028]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-025: Per-component digests are untested with two writers on one component

## Current state

Option C (ledger format version 2) takes digests per component. That is correct for the M2 scene only because each component has one writer. A component with two writers would attribute a fault wrongly, and this has not been tested.

## Desired state

Either a test and an attribution rule that handles two writers on one component, or a recorded limit that the format cannot handle it.

## Decision

Not yet decided. An agent is to decide and record the decision and its reasons here.
