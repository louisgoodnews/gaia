---
id: STORY-031
type: story
title: "Declared-access event streams"
status: done
resolution: completed
priority: medium
epic: EPIC-027
milestone: MS-009
blocked_by: []
blocks: [STORY-032, STORY-033]
relates_to: [BUG-009]
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/engine/SYSTEM-MANIFEST.md]
commits: []
pull_requests: []
labels: [events, determinism]
created: 2027-01-01
updated: 2027-01-02
---

# STORY-031: Declared-access event streams

## User story

As an engine developer, I want systems to emit and read typed `EventStream<T>` buffers declared in their manifests, so that I get pub/sub decoupling without callbacks, hidden dependencies, or heap allocations.

## Acceptance criteria

- [x] Given a clean scene with declared `reads` and `writes` on `EventStream<T>`, when systems emit and consume events across phases, then reads see a frozen immutable slice with zero heap allocations. (`TASK-042`, `TASK-043`)
- [x] Given a system that reads or writes an undeclared `EventStream<T>`, when `tools/manifest` runs, then the check fails naming the violating system and stream. (`TASK-044`)

## Resolution

Completed on `main` by `TASK-042` (contract and ADR), `TASK-043` (region-backed `EventStream<T>` buffers, PR #37), and `TASK-044` (event stream manifest enforcement, PR #38).

## Notes

Part of `EPIC-027` (`MS-009`).
