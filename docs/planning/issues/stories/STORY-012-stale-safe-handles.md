---
id: STORY-012
type: story
title: "Stale-safe handles"
status: done
resolution: completed
epic: EPIC-012
priority: medium
milestone: MS-003
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: []
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-012: Stale-safe handles

## Summary

Generational handles in the store: an index plus a generation, a stale-handle error in debug and release builds, and generation reuse on index recycling.

## Acceptance criteria

- [x] A stale handle returns an error in debug and release builds.
- [x] A recycled index has a new generation, and the old handle is refused.
- [x] The lookup cost is measured and recorded.

## Design

A new package, `gaia.store` (`crates/store`), with no dependencies. `Handle` is an index and a generation. The store keeps,
per slot, a generation and a live flag, and a free list. `Store.remove` bumps the slot's generation and frees the slot, so
a handle issued before the removal no longer matches. `Store.create` reuses a freed slot under its bumped generation. A
slot at the largest generation is retired rather than reused, so the generation never wraps back to an old handle's.

`Store.resolve` returns the slot, or fails with `HandleError.Stale` (a slot that was removed or reissued) or
`HandleError.Unknown` (an index past the table). It is a run-time check that returns an error value, not an assertion, so
it holds in debug and release builds alike.

## Verification

- Debug: `BLOOD_NO_VERDICT_CACHE=1 blood test crates/store`: 6 of 6 pass. Covers a live handle resolving, a stale handle
  refused after removal, a refused removal of a stale handle changing nothing, a recycled index refusing the old handle,
  a live handle still working after others are removed, and an unknown index.
- Release: `BLOOD_NO_VERDICT_CACHE=1 blood test crates/store --release`: 6 of 6 pass. The same tests run at -O3, so the
  stale-handle error path is exercised in a release build.
- `blood lint crates/store`: 0 findings. `scripts/check.sh --fast`: passes.

## Lookup cost

Measured with `blood bench crates/store/store_bench.blood --samples 40` (built at -O3), three interleaved rounds with the
order alternated each round. Each step is one lookup over 4096 live slots. Handle: `Store.resolve` of a live handle.
Baseline: a plain index lookup of the same table (a bounds check and one load, the shape of `World.position_at`).

| Round | Handle median ns | Handle p95 ns | Plain median ns | Plain p95 ns |
|---|---|---|---|---|
| 1 | 1.54 | 1.67 | 1.83 | 2.06 |
| 2 | 1.51 | 1.65 | 1.79 | 2.03 |
| 3 | 1.65 | 2.18 | 1.80 | 2.08 |

Median of the round medians: handle 1.54 ns (round range 1.51 to 1.65), plain 1.80 ns (round range 1.79 to 1.83). On this
machine the generation check added no measurable cost over the plain lookup; the handle was not slower. The two loops are
not identical in shape, so this bounds the cost rather than isolating it. The stale-handle path is not timed.
