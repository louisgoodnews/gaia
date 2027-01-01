---
id: STORY-024
type: story
title: "Measure the frame-digest cost against the budget"
status: ready
resolution: null
priority: medium
epic: EPIC-009
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [STORY-022, STORY-021, GAP-022, GAP-021]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-024: Measure the frame-digest cost against the budget

## Summary

STORY-022 added per-system digests and did not time them. Measure the frame with the new digests against the loop frame, interleaved, and record the result against the 16.67 ms budget base (GAP-022).

## Acceptance criteria

- [ ] The frame cost with digests is measured in interleaved rounds, with median and spread, and the ledger's share against the loop is recorded.
- [ ] The result is set against the 16.67 ms fixed-step budget base, with a pass or fail stated.
- [ ] If the digests change the ledger's time materially compared with STORY-021's figure, the change is recorded in LEDGER-FAULT-LOCALISATION.md.
