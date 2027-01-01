---
id: GAP-027
type: gap
title: "Can the ledger's state hash reuse the loop's per-frame hash?"
status: open
resolution: null
priority: high
area: engine
epic: EPIC-009
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-021, GAP-024, STORY-024]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-027: Can the ledger's state hash reuse the loop's per-frame hash?

## Current state

GAP-021 prefers reusing the loop's step hash as the ledger's state hash, so positions are not hashed twice. It is not prototyped, and its cost and effect on the fault score are unmeasured.

## Desired state

A prototype and measurement of the reuse, and a decision on whether to adopt it, with the fault score kept at 20 of 20.

## Decision

Not yet decided. An agent is to decide and record the decision and its reasons here.
