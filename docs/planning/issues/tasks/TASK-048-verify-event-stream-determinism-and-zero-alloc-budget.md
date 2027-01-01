---
id: TASK-048
type: task
title: "Verify event stream determinism and zero-alloc budget"
status: done
resolution: completed
priority: medium
story: STORY-033
milestone: MS-009
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/rules/testing.md]
commits: [12d3555]
pull_requests: []
labels: [events, testing, determinism, perf]
created: 2027-01-01
updated: 2027-01-01
---

# TASK-048: Verify event stream determinism and zero-alloc budget

## Description

Add property and budget tests exercising `EventStream<T>` across 1 000 frames: assert `@budget(max_heap_allocs: 0)` on emit/consume loops, confirm byte-identical per-frame ledger hashes when registration order is permuted, and verify that wall-clock `cost_ns` changes never alter simulation hashes.

## Definition of done

- [x] Tests implemented and passing
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Completed. `crates/region/event_stream_budget_tests.blood` runs 1000 `Frame` cycles on one pre-sized `EventStream` under `@budget(max_heap_allocs: 0)`. Fact order and the parent link match on frame 0 and frame 999. `crates/ledger/causal_ledger_tests.blood` seals the same facts in two push orders and compares `causal_hash`. Frames that differ only in `cost_ns` and `budget_ns` keep that hash, and `verify_causal_chain` stays intact. The hash input is unchanged. Region passed 19 tests and the ledger passed 92 on 12d3555. The full check is recorded on the close commit.

## Notes

Implements the verification criteria from section 7 of `docs/vision/REPORT-004-causal-event-streams.md`.
