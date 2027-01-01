---
id: GAP-031
type: gap
title: "Handles carry no store identity, so a handle from another store can resolve"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: EPIC-012
story: STORY-012
milestone: MS-003
blocked_by: []
blocks: []
relates_to: [STORY-012, EPIC-012]
duplicate_of: null
references: [docs/vision/VISION.md, docs/decisions/DEC-014-handle-does-not-name-its-store.md]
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

Accepted, recorded in [DEC-014](../../../decisions/DEC-014-handle-does-not-name-its-store.md). A handle stays an index and a generation. The stale check does not cover a handle used in the wrong store, and M3 did not require it to. A store-scoped type does not close the hole, because Blood has no lifetime syntax and two stores of one type are the same type. A later milestone that has two stores and must refuse a cross-store handle puts a store identity in the handle.
