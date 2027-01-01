---
id: TASK-048
type: task
title: "Verify event stream determinism and zero-alloc budget"
status: backlog
resolution: null
priority: medium
story: STORY-033
milestone: MS-009
blocked_by: [TASK-042]
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/rules/testing.md]
commits: []
pull_requests: []
labels: [events, testing, determinism, perf]
created: 2027-01-01
updated: 2027-01-01
---

# TASK-048: Verify event stream determinism and zero-alloc budget

## Description

Add property and budget tests exercising `EventStream<T>` across 1 000 frames: assert `@budget(max_heap_allocs: 0)` on emit/consume loops, confirm byte-identical per-frame ledger hashes when registration order is permuted, and verify that wall-clock `cost_ns` changes never alter simulation hashes.

## Definition of done

- [ ] Tests implemented and passing
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

When closed: what was delivered, with links to commits or PRs. When dropped: why.

## Notes

Implements the verification criteria from section 7 of `docs/vision/REPORT-004-causal-event-streams.md`.
