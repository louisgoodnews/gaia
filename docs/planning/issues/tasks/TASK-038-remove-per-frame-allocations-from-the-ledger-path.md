---
id: TASK-038
type: task
title: "Remove per-frame allocations from the ledger path"
status: done
resolution: completed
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

- [x] Ledger frame work allocates nothing per frame, measured with heap_allocs over a full run. Per frame: met (budget test over 600 frames, and each frame's systems are inline). Full run: not met. The 141 allocations are the setup (7) plus about 13 a sealed record, so the count grows with records, not with frames; see Resolution. Full run: now met by TASK-041, which makes a full run's allocations the setup count only (11 for 600 frames and for 1200 frames).
- [x] The fault score and the pinned trace digest are unchanged.

## Resolution

Status stays in progress. The per-frame part is met; the full-run part is not.

Branch `task/task-038-finish`, from `origin/main`. Not pushed. Commit `8344495` changes the frame fact.

**Heap allocations over a full `run_with_ledger` run (600 frames, clean fault), as `std.perf.heap_allocs()` deltas:**

| Measure | Before | After |
|---|---|---|
| Full ledger run | 741 (2539 before the TASK-038 frame-work change) | 141 |
| Setup (`RUN_SETUP_ALLOCS`) | 7 | 7 |
| Per sealed record (10 records) | about 13 | about 13 |
| Per frame, from the frame work | 0 (budget test) | 0 (budget test) |
| Per frame, retained | 1 (the fact's systems `Vec`) | 0 (systems held inline in a fixed array of four) |

The count is the setup plus the storage each sealed record takes (its frames `Vec`, the bytes it hashes, and its place in the record list). It does not
grow with frames: the probe run measured 21 allocations at 60 frames, 140 at 600 and 271 at 1200, each record about 13. The brief asks
for the setup count only, so the full-run criterion is not met. Reaching it needs the records stored in run-owned flat storage rather
than one `Vec` of frames per record, which changes `Record`, `read_frame` and `records_in_range`. That is a larger change than this task.

**Change.** `FrameFact.systems` is `[SystemFact; 4]` with `system_count: u64`. `new_frame` and `with_system` build a frame, and
`with_system` traps past four systems. `system_at` reads one. The record bytes are unchanged: `put_frame` writes the same count and fields,
and `FORMAT_VERSION` stays 3. The scene's two frame builders and the ledger tests use the builders.

**Tests and checks.** `blood test` uncached on `crates/ledger` (15/15), `crates/phoebe` (16/16) and `crates/scene` (37/37). `blood lint` has
0 findings for all three. `scripts/check.sh --fast` passes. The fault score is 20 of 20 and the pinned trace digest in `hash_tests.blood` is
unchanged. The ledger's verify results and every existing assertion are unchanged; `LEDGER_RUN_ALLOCS` is the only pinned value that moved
(741 to 141).

**Open.** The full-run bar above, and the records' own storage.
