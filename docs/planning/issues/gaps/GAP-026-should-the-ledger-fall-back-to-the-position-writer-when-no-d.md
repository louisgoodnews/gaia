---
id: GAP-026
type: gap
title: "Should the ledger fall back to the position writer when no digest differs?"
status: open
resolution: null
priority: medium
area: engine
epic: EPIC-009
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-021, TASK-023, STORY-022]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-026: Should the ledger fall back to the position writer when no digest differs?

## Current state

GAP-021 and STORY-022 record a fallback to the position writer when no system digest differs. TASK-023 removed that fallback: the query now names no system in that case. The 20 faults never triggered it, so the score is unaffected, but the decision record still describes the fallback.

## Desired state

One decision: keep or drop the fallback, with the reason, and the decision record updated to match the code.

## Decision

Not yet decided. An agent is to decide and record the decision and its reasons here.
