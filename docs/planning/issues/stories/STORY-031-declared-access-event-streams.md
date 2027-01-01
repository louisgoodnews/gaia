---
id: STORY-031
type: story
title: "Declared-access event streams"
status: ready
resolution: null
priority: medium
epic: EPIC-027
milestone: MS-009
blocked_by: []
blocks: [STORY-032, STORY-033]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/engine/SYSTEM-MANIFEST.md]
commits: []
pull_requests: []
labels: [events, determinism]
created: 2027-01-01
updated: 2027-01-01
---

# STORY-031: Declared-access event streams

## User story

As an engine developer, I want systems to emit and read typed `EventStream<T>` buffers declared in their manifests, so that I get pub/sub decoupling without callbacks, hidden dependencies, or heap allocations.

## Acceptance criteria

- [ ] Given a clean scene with declared `reads` and `writes` on `EventStream<T>`, when systems emit and consume events across phases, then reads see a frozen immutable slice with zero heap allocations.
- [ ] Given a system that reads or writes an undeclared `EventStream<T>`, when `tools/manifest` runs, then the check fails naming the violating system and stream.

## Resolution

When closed: what was delivered. When dropped: why the story is no longer wanted.

## Notes

Part of `EPIC-027` (`MS-009`).
