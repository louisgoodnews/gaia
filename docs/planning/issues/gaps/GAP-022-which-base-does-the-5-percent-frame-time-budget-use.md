---
id: GAP-022
type: gap
title: "Which base does the 5 percent frame-time budget use?"
status: open
resolution: null
priority: high
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-010, GAP-021, TASK-029]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-022: Which base does the 5 percent frame-time budget use?

## Current state

The budget is 5 percent of a frame (vision 6.9). GAP-021 measured the ledger against the loop frame (about 193 microseconds, with its trace hash). Against a 60 Hz frame (16.7 milliseconds) the ledger is far inside the budget. The two bases give opposite answers.

## Desired state

One recorded base for the budget, with the reason, and the measurement that applies it.

## Decision

Not yet decided. An agent is to decide and record the decision and its reasons here.
