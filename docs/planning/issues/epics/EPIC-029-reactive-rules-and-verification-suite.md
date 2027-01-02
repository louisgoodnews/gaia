---
id: EPIC-029
type: epic
title: "Reactive rules and verification suite"
status: done
resolution: completed
priority: medium
milestone: MS-009
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/vision/REPORT-001-reversible-exact-simulation.md, docs/vision/REPORT-003-causal-mesh-wave-acoustics.md]
commits: []
pull_requests: []
labels: [events, testing, reactive]
created: 2027-01-01
updated: 2027-01-02
---

# EPIC-029: Reactive rules and verification suite

## Summary

Prototype declarative, dirty-chunk reactive rules over component tables and causal event facts in `gaia.scene`, and verify registration-order determinism and zero-allocation budgets across 1 000 frames.

## Acceptance criteria

- [x] A dirty-chunk reactive rule prototype runs inside `gaia.scene` with zero callbacks and zero re-entrant dispatch. (`TASK-047`)
- [x] Property tests confirm byte-identical per-frame ledger hashes across permuted registration orders and zero heap allocations over 1 000 frames. (`TASK-048`)

## Resolution

Completed on `main` (`STORY-033`, `TASK-047`, `TASK-048`).

## Notes

Implements Proposal C and the verification criteria of `docs/vision/REPORT-004-causal-event-streams.md`.
