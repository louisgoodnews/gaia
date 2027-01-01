---
id: GAP-028
type: gap
title: "Which statements are stale after the ledger changes?"
status: open
resolution: null
priority: medium
area: engine
epic: EPIC-009
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-021, TASK-023, GAP-021]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-028: Which statements are stale after the ledger changes?

## Current state

Three records are out of date: VISION section 3.1 says compile-time code generation is confirmed, but that covers only built-in derives; TASK-021 says no repository manifests exist to check, which is stale since the gate reads two; and TASK-023's unit-test box is open with no tests added.

## Desired state

Each stale statement corrected or its scope stated, and the TASK-023 box either ticked with its reason or a test added.

## Decision

Not yet decided. An agent is to decide and record the decision and its reasons here.
