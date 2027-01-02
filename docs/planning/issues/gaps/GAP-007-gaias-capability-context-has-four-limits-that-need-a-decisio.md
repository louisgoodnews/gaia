---
id: GAP-007
type: gap
title: "Gaia's capability context has four limits that need a decision"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-018, TASK-020, TASK-050]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---

# GAP-007: Gaia's capability context has four limits that need a decision

## Current state

gaia.themis allows one read and one write component per context, lets any caller open a context with a wider declaration (package-wide priv), does not enforce write exclusivity between systems, and does not route all access through the context.

## Desired state

A decision on which limits to fix, and when: per-system contexts, restricted construction, exclusivity checks, and routing through the store (M3).

## Notes

The store design of M3 is the likely place for the last item.

## Decision

Accepted by the project owner, without review, on the research recommendation in [docs/engine/RECOMMENDATIONS-DESIGN.md](../../../engine/RECOMMENDATIONS-DESIGN.md): Fix now: several reads and writes per context, and restricted construction through a ContextGrant service. Defer write exclusivity and store routing to M3.
