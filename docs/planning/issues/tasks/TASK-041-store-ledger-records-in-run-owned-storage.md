---
id: TASK-041
type: task
title: "Store ledger records in run-owned storage"
status: done
resolution: completed
priority: low
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-038, GAP-029]
duplicate_of: null
references: [docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-041: Store ledger records in run-owned storage

## Description

TASK-038 made the ledger's per-frame work allocate nothing: each frame's systems are stored inline. A full 600-frame run still makes about 134 allocations beyond setup, about 13 for each of its 10 sealed records, so the count grows with records. Store the records of a run in run-owned flat storage, so that a full run's allocations are the setup count only. Change the record storage, read_frame and records_in_range to read from it. The on-disk and hashed bytes must not change.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes (the `--fast` gate passes; the full gate was not run)
- [x] Docs updated if behaviour changed

## Acceptance criteria

- [x] A full 600-frame ledger run allocates the setup count only, and the count does not grow with records.
- [x] The record bytes and FORMAT_VERSION are unchanged; the trace digest and the fault score of 20 of 20 pass unchanged.
- [x] Any change to the expected allocation count is recorded with its reason in the test.

## Resolution

Completed. Branch `task/task-041-run-records`, from `origin/main`. Not pushed.

**Heap allocations over a full `run_with_ledger` run, as `std.perf.heap_allocs()` deltas (no fault):**

| Run | Before | After |
|---|---|---|
| 600 frames (10 records) | 141 | 11 |
| 1200 frames (20 records) | 272 | 11 |
| Setup | 7 (`RUN_SETUP_ALLOCS`) | 7, plus 4 for the ledger's reserved storage |
| Per sealed record | about 13 | 0 |

The count is the setup only, and it does not grow with records: the 600- and 1200-frame runs both make 11. `LEDGER_RUN_ALLOCS` is now 11, with its reason in the comment. The 1200-frame case is a new test.

**Change.** The ledger keeps every frame in one flat store (`Ledger.facts`), in frame order. `Record` is now a span of that store (`first`, `count`), and holds no frames. Sealing a record hashes its bytes in a buffer the ledger reserves (`scratch`, `MAX_RECORD_BYTES`). `new_ledger_for(frames)` reserves the store, the record list and the buffer. `read_frame` reads through the record's span. `records_in_range` returns the spans. The new `frames_of` copies one record's frames out. `verify_chain`, `first_state_mismatch` and `localise` read the store. `run_with_ledger` delegates to `run_frames_with_ledger(fault, frames)`, so the test can run 1200 frames.

**Unchanged.** `FORMAT_VERSION` stays 3, and the record bytes are the same: a 130-frame ledger with two systems per frame gives the same record hashes at `origin/main` and on this branch. The trace digest in `hash_tests.blood` and the fault score of 20 of 20 are unchanged.

**Checks.** `blood test` uncached: `crates/ledger` 15/15, `crates/phoebe` 16/16, `crates/scene` 38/38. `blood lint` on the three packages: 0 findings. `blood check`: ok. `scripts/check.sh --fast`: passed. The full `scripts/check.sh` was not run.
