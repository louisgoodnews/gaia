---
id: EPIC-001
type: epic
title: "Deterministic numerics"
status: done
resolution: completed
priority: high
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0009-q32-product-and-overflow.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-001: Deterministic numerics

## Summary

Simulation state uses Q32.32 fixed-point in gaia.core, with tested multiplication and generated trigonometry.

## Acceptance criteria

- [x] Integer math in gaia.core passes property tests against a reference model, and trig tables are generated and hashed.
