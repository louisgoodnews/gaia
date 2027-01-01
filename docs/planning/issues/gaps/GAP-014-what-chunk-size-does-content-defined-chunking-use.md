---
id: GAP-014
type: gap
title: "What chunk size does content-defined chunking use?"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: null
story: null
milestone: MS-004
blocked_by: []
blocks: []
relates_to: [EPIC-005]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-014: What chunk size does content-defined chunking use?

## Current state

Vision section 10, question 5: the target size and threshold for chunking in 6.4 have not been measured on real assets.

## Desired state

A measured chunk size and threshold, recorded in the vision or an ADR.

## Notes

Needs real assets, which the build milestone will provide.

## Decision

Accepted by the project owner, without review, on the measurement recommendation in [docs/engine/RECOMMENDATIONS-MEASURE.md](../../../engine/RECOMMENDATIONS-MEASURE.md): No binary assets exist in the repository, so no number is given. Start the sweep at 64 KiB average (16 KiB min, 256 KiB max), and sweep 4 KiB to 1 MiB on real data at M4.
