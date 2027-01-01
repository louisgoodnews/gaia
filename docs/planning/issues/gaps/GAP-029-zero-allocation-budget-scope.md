---
id: GAP-029
type: gap
title: "Is the zero-allocation budget per frame or per run?"
status: open
resolution: null
priority: medium
area: engine
epic: EPIC-021
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-029, TASK-038, TASK-039]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# GAP-029: Is the zero-allocation budget per frame or per run?

## Current state

TASK-029 ticked its budget criterion on a per-frame reading. A full run still makes 7 setup allocations (the world's digest list, the frame order, the input and hash buffers and the trace vector), and the test's expected count was changed from 5 to 7 in scene_tests.blood during the integration. The ledger's per-frame work is outside the budget (TASK-038).

## Desired state

One recorded scope for the budget, with the reason: per frame, or per run with a stated fixed setup count. And a decision on whether the 7-setup count is accepted.

## Decision

Not yet decided. An agent is to decide and record the decision and its reasons here.
