---
id: GAP-016
type: gap
title: "How does Blood dispatch for the interaction rules?"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: null
story: null
milestone: MS-007
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-016: How does Blood dispatch for the interaction rules?

## Current state

Vision section 10, question 7: does Blood provide a dispatch mechanism suited to 6.5, or is the generated table the long-term answer?

## Desired state

A decision on the dispatch mechanism for 6.5, if 6.5 is the approach chosen in M7.

## Notes

Depends on which approach M7 explores.

## Decision

Accepted by the project owner, without review, on the research recommendation in [docs/engine/RECOMMENDATIONS-DESIGN.md](../../../engine/RECOMMENDATIONS-DESIGN.md): Dispatch through a registered table of fn values keyed by integer kind ids, with a named PairError for unregistered pairs, checked by a Gaia generator.
