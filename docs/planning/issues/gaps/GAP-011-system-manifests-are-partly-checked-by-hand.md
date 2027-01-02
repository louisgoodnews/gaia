---
id: GAP-011
type: gap
title: "System manifests are partly checked by hand"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-021, TASK-050]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---

# GAP-011: System manifests are partly checked by hand

## Current state

observed_writes is written by hand, reads are not checked, and budgets are not measured. Vision 6.10 says budgets should be generated from measurement.

## Desired state

Observed writes are extracted from the code, reads are checked, and budgets come from measurement.

## Notes

The manifest checker does not yet cover reads.

## Decision

Accepted by the project owner, without review, on the research recommendation in [docs/engine/RECOMMENDATIONS-DESIGN.md](../../../engine/RECOMMENDATIONS-DESIGN.md): Derive observed writes and reads from the call graph and signatures, discover systems by their Ctx signature, and take budgets from blood bench p95 with headroom.
