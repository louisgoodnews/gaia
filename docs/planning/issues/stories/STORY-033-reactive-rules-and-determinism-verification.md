---
id: STORY-033
type: story
title: "Reactive rules and determinism verification"
status: done
resolution: completed
priority: medium
epic: EPIC-029
milestone: MS-009
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md]
commits: []
pull_requests: []
labels: [events, testing, reactive]
created: 2027-01-01
updated: 2027-01-02
---

# STORY-033: Reactive rules and determinism verification

## User story

As an engine developer, I want declarative reactive rules evaluated on dirty chunks and verified for order-invariance and zero allocations, so that event-driven gameplay stays deterministic and fast.

## Acceptance criteria

- [x] Given a dirty-chunk reactive rule in `gaia.scene`, when source components or event facts change, then the rule emits derived facts carrying the parent `fact_id` without callbacks. (`TASK-047`)
- [x] Given 1 000 frames with permuted registration orders, when the determinism test runs, then all frame hashes match and zero heap allocations occur. (`TASK-048`)

## Resolution

Completed on `main` by `TASK-047` (dirty-chunk reactive rules prototype in `gaia.scene`) and `TASK-048` (event-stream determinism and zero-allocation budget verification).

## Notes

Part of `EPIC-029` (`MS-009`).
