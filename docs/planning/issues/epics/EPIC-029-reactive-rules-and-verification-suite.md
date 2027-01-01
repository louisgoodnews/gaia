---
id: EPIC-029
type: epic
title: "Reactive rules and verification suite"
status: backlog
resolution: null
priority: medium
milestone: MS-009
blocked_by: [EPIC-027, EPIC-028]
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/vision/REPORT-001-reversible-exact-simulation.md, docs/vision/REPORT-003-causal-mesh-wave-acoustics.md]
commits: []
pull_requests: []
labels: [events, testing, reactive]
created: 2027-01-01
updated: 2027-01-01
---

# EPIC-029: Reactive rules and verification suite

## Summary

Prototype declarative, dirty-chunk reactive rules over component tables and causal event facts in `gaia.scene`, and verify registration-order determinism and zero-allocation budgets across 1 000 frames.

## Acceptance criteria

- [ ] A dirty-chunk reactive rule prototype runs inside `gaia.scene` with zero callbacks and zero re-entrant dispatch.
- [ ] Property tests confirm byte-identical per-frame ledger hashes across permuted registration orders and zero heap allocations over 1 000 frames.

## Resolution

When closed: what was delivered. When dropped: why the work is no longer wanted.

## Notes

Implements Proposal C and the verification criteria of `docs/vision/REPORT-004-causal-event-streams.md`.
