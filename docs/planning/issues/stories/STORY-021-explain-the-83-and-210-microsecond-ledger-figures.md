---
id: STORY-021
type: story
title: "Explain the 83 and 210 microsecond ledger figures"
status: done
resolution: completed
priority: high
epic: EPIC-009
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-024, GAP-021, TASK-028]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-021: Explain the 83 and 210 microsecond ledger figures

## Summary

Find out why the ledger cost measured in TASK-028 (83 microseconds a frame) and in GAP-021 (about 210) differ, and settle on one measured ledger cost for the budget.

## Acceptance criteria

- [x] The cause of the difference is recorded, with interleaved measurements of the hash alone and of the whole ledger.
- [x] One ledger cost per frame, with its median and spread, is recorded as the figure the budget decision relies on.
- [x] The TASK-028 figure is either reproduced or marked as not reproduced, in docs/engine/LEDGER-FAULT-LOCALISATION.md.
