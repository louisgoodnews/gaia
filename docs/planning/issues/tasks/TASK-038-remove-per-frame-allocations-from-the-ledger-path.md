---
id: TASK-038
type: task
title: "Remove per-frame allocations from the ledger path"
status: in-progress
resolution: null
priority: medium
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-029]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-038: Remove per-frame allocations from the ledger path

## Description

frame_fact, positions_of and take_digests in crates/scene/fault_ledger.blood still allocate per frame. These sit outside the zero-allocation budget.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed (no behaviour changed, so no doc needed)

## Acceptance criteria

- [ ] Ledger frame work allocates nothing per frame, measured with heap_allocs over a full run. Not met: the step, digests and state hash allocate nothing (budget test), but each frame's fact still owns a systems list that the ledger keeps, one allocation a frame. See Resolution.
- [x] The fault score and the pinned trace digest are unchanged.

## Resolution

Branch `task/task-038-ep21`, from `origin/main` (`366788f`). Not pushed.

**Heap allocations over a full `run_with_ledger` run (600 frames, clean fault), as `std.perf.heap_allocs()` deltas:**

| Measure | Before | After |
|---|---|---|
| Full ledger run | 2539 (about 4 a frame) | 742 |
| Per frame, from the frame work | about 4 (three measured: positions list, hash byte buffer, fact list; one not isolated) | 0 (budget test) |
| Per frame, retained | none | 1 (the fact's systems list, kept in the record) |
| Batch-level (open list, record bytes, record list) | about 140 | 142 |

Before, `positions_of` built a list and `positions_hash` a byte buffer each frame. Now `positions_hash_into` writes the
positions straight into one caller-owned buffer, with the same bytes. `take_digests_into` moves the digests into one
caller-owned list, and `take_digests` (which used `std.mem.take`) is left for the other callers. `frame_fact` still builds a
`Vec` for its two systems, and the ledger keeps it, so one allocation a frame remains. That is a ledger-crate type decision (a
fixed inline system list in `FrameFact`), outside the allocation paths this task may touch, so it is not done here.

**Tests.** `crates/scene/ledger_alloc_tests.blood`: the frame work over 600 frames under `@budget(max_heap_allocs: 0)`; the
full run's pinned count of 742; the buffered positions hash equals `positions_hash(positions_of(w))` over 120 frames.
`crates/phoebe/loop_digest_tests.blood`: `take_digests_into`. `RUN_SETUP_ALLOCS` and the scene's setup count are unchanged.

**Fault score and trace.** The fault score is 20 of 20 with at most 3 query calls. The pinned trace digest and the hash
tests are unchanged, and the state hash bytes are the same as before. `blood test` on `crates/ledger`, `crates/phoebe` and
`crates/scene` passes (65 of 65, uncached), `blood lint` reports 0 findings, and `scripts/check.sh --fast` passes.

**Open.** The acceptance box for the full run stays open: the full run still makes one allocation a frame, from
`FrameFact.systems`. Closing it needs the fact's system list stored without a heap `Vec`, a change to `crates/ledger`.
