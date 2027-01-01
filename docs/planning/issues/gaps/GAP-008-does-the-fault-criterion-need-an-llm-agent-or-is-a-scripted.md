---
id: GAP-008
type: gap
title: "Does the fault criterion need an LLM agent, or is a scripted procedure enough?"
status: accepted
resolution: accepted
priority: medium
area: docs
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-023, EPIC-009, MS-002]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-008: Does the fault criterion need an LLM agent, or is a scripted procedure enough?

## Current state

TASK-023 scored a scripted query procedure: 10 of 20, with at most 3 calls each. Exit criterion 3 says 'an agent', and the milestone risk of M8 already notes the difference.

## Desired state

A decision on whether the criterion is met by a scripted procedure, by an LLM measured against the same task, or by both.

## Notes

Changing the criterion is a change to the milestone, so it needs a decision record.

## Decision

Accepted by the project owner, without review, on the measurement recommendation in [docs/engine/RECOMMENDATIONS-MEASURE.md](../../../engine/RECOMMENDATIONS-MEASURE.md): Read criterion 3 as a fixed scripted procedure, and move the LLM reading to M8. Neither counts until GAP-003 is decided, because the ledger cannot name the 10 velocity faults.
