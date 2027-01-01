---
id: STORY-014
type: story
title: "Frame regions"
status: in-progress
resolution: null
epic: EPIC-014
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
# STORY-014: Frame regions

## Summary

The frame region and its bounded reset: scratch storage freed wholesale at frame end, with a reset time independent of object count and stale references refused after reset.

## Acceptance criteria

- [ ] A frame region resets in a time independent of its object count, measured at two or more counts.
- [x] A reference into a frame region is refused after its reset.
- [x] The reset time and its spread are recorded.

## Design

The package `gaia.region` (`crates/region/`) holds a `FrameRegion`: a flat `Vec<Object>` and a generation counter.
`alloc` pushes an object and returns a `Ref` (index and the generation at allocation). `reset` moves the generation on and
clears the list; it visits no object and allocates nothing. `read` checks the generation first (`RegionError.Stale`), then
the index (`RegionError.OutOfRange`), so a `Ref` from before a reset is refused, never read. The timing program is the
tool package `gaia.regionbench` (`tools/regionbench/`), added to `workspace.blood`, because a library package declares
`caps: []` and cannot write to standard error.

## Tests

`crates/region/region_tests.blood` (7 tests, all passing uncached): a new region is empty; an object reads back; reset
with 10 objects and with 100000 objects empties the list and refuses an old `Ref`; a new `Ref` after reset reads, and an
old one with an index back in range is still refused; a `Ref` past the held objects is `OutOfRange`; reset allocates
nothing (`std.perf.heap_allocs` delta 0 at 10 and at 100000 objects, plus a `max_heap_allocs: 0` budget wrapper).

## Measurements

`blood run --release tools/regionbench`, 5 interleaved rounds, 200 samples per count per round. Each sample stores the
objects first (untimed), then times one `reset` with `std.perf.now_ns`. Times are nanoseconds.

| objects held before reset | median of round medians | round medians | overall p25 to p75 range |
|---|---|---|---|
| 10 | 28 | 28, 28, 28, 42, 27 | 26 to 44 |
| 10000 | 37 | 37, 37, 37, 51, 36 | 35 to 58 |
| 1000000 | 64 | 64, 64, 82, 64, 64 | 62 to 86 |

**The reset time grows with the count in this harness.** It is not independent of the count, so the first criterion is
not verified. Diagnostics, each a single temporary edit that was reverted and not committed:
- Without the `clear` call (generation only), 1000000 objects still took about 58 to 62 ns, so `clear` is not the cause.
- With capacity for 1000000 objects but only 10 held, the reset took 28 to 29 ns at every capacity, so the rise follows the
  objects written before the timed window.
- A 20000000-iteration spin before the timed reset did not lower the 1000000 case (median 67 to 70 ns), so cache settling
  after the fill is not the whole explanation.
The cause is not isolated. The reset's own code visits no object, but the timed window is affected by the fill.

## Status

Status is in-progress. The first criterion (independence of count) is open until the measurement is explained or the
harness is changed to separate the fill's effect. The other two criteria are verified by the tests and the table above.
