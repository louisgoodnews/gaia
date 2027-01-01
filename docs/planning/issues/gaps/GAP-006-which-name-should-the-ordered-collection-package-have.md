---
id: GAP-006
type: gap
title: "Which name should the ordered-collection package have?"
status: accepted
resolution: accepted
priority: medium
area: docs
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-024]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-006: Which name should the ordered-collection package have?

## Current state

TASK-024 put the ordered collections in gaia.core, because the naming rule needs a Titan name and no Titan in the vision's module map fits.

## Desired state

A package name for the collections, either a Titan with an ADR, or an amended naming rule.

## Notes

CONTRACT 11.1 requires Titan names for packages.

## Decision

Accepted by the project owner, without review, on the research recommendation in [docs/engine/RECOMMENDATIONS-DESIGN.md](../../../engine/RECOMMENDATIONS-DESIGN.md): Amend CONTRACT 11.1 by ADR so gaia.core may hold named foundation collections (new 11.3). No unused Titan fits.
