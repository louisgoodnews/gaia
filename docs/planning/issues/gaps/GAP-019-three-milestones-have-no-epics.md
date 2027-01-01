---
id: GAP-019
type: gap
title: "M6 and M7 had no epics for their exit lines"
status: accepted
resolution: accepted
priority: medium
area: docs
epic: null
story: null
milestone: MS-006
blocked_by: []
blocks: []
relates_to: [MS-006, MS-007, MS-008]
duplicate_of: null
references: [docs/vision/VISION.md, docs/decisions/DEC-015-m6-and-m7-exit-line-epics.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-019: M6 and M7 had no epics for their exit lines

## Current state

M6 (Network) and M7 (Explore) had exit criteria and no epic that stated those lines. M8 (Agent control) already has EPIC-022 through EPIC-026. EPIC-018, EPIC-019 and EPIC-020 measure later frame cost. They do not state the M6 or M7 exits.

## Desired state

Epics and stories for the M6 and M7 exit lines, drafted the way M2 was, without choosing an explore approach.

## Decision

Accepted, recorded in [DEC-015](../../../decisions/DEC-015-m6-and-m7-exit-line-epics.md). EPIC-030 and STORY-034 carry the MS-006 lines. EPIC-031 and STORY-035 carry the MS-007 line and do not pick 6.5, 6.7 or 6.8. GAP-016 applies only if the measurements later choose 6.5. M8 is unchanged.

## Notes

GAP-016 and GAP-018 are accepted. They were the scope decisions this gap was waiting on.
