---
id: GAP-031
type: gap
title: "Handles carry no store identity, so a handle from another store can resolve"
status: open
resolution: null
priority: medium
area: engine
epic: EPIC-012
story: STORY-012
milestone: MS-003
blocked_by: []
blocks: []
relates_to: [STORY-012, EPIC-012]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-031: Handles carry no store identity, so a handle from another store can resolve

## Current state

A store handle is an index and a generation. It carries no identity for the store it came from. A handle from one store resolves in another store if its index and generation happen to match. The stale-handle check (EPIC-012) does not cover this case, and its closure did not depend on it.

## Desired state

A decision on whether a handle must name its store, and if so how: a store identity in each handle, a store-scoped type that the compiler keeps apart, or a recorded reason that the risk is accepted for this milestone.

## Decision

Not yet decided. An agent is to decide and record the decision and its reasons here.
