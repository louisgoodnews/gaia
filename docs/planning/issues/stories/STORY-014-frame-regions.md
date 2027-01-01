---
id: STORY-014
type: story
title: "Frame regions"
status: done
resolution: completed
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

- [x] A frame region resets in a time independent of its object count, measured at two or more counts.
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

The first harness (before the warm-up below) timed one `reset` after an untimed fill, 5 rounds:

| objects held before reset | median of round medians | round medians |
|---|---|---|
| 10 | 28 | 28, 28, 28, 42, 27 |
| 10000 | 37 | 37, 37, 37, 51, 36 |
| 1000000 | 64 | 64, 64, 82, 64, 64 |

Corrected harness (`tools/regionbench`): before each window, untimed, the clock is read 100 times and a 2-object scratch
region is reset. Each round times a `reset` window and, beside it, an empty control window (clock reads only) at 10, 10000,
100000 and 1000000 objects; 5 rounds, 200 samples per window. Three runs; the values are medians of round medians, in ns.
Run 2 shared the host with another process: its control at 1000000 ranged 64 to 183 ns, so its 1000000 values are noisy.

| objects | reset, run 1 / 2 / 3 | empty control, run 1 / 2 / 3 |
|---|---|---|
| 10 | 28 / 28 / 37 | 28 / 28 / 37 |
| 10000 | 28 / 29 / 38 | 29 / 35 / 38 |
| 100000 | 29 / 30 / 39 | 36 / 33 / 39 |
| 1000000 | 36 / 36 / 53 | 56 / 168 / 61 |

Reset minus control in the same round is at most +1 ns in runs 1 and 3 at every count (run 1: -1 to -24 at 100000 and -15
to -23 at 1000000; run 3: -3 to -13 at 1000000). Run 2 has one +3 at 100000 and is otherwise negative.

## Matched measurement (residual)

`tools/regionbench` now times three window kinds in every round, interleaved: the reset of the held region; a reset of a
two-object scratch region (the same call, count-independent work, after the same fill and warm-up); and an empty window of
clock reads. The order of counts and of kinds rotates between rounds (9 rounds, 200 samples per window). The residual is the
reset minus the scratch control in the same round. Medians of round medians, in ns, for three runs:

| objects | reset | scratch-reset control | reset minus control (median; round range) |
|---|---|---|---|
| 10 | 27 / 28 / 27 | 27 / 28 / 27 | 0 / 0 / 0 (-1 to +2) |
| 10000 | 27 / 31 / 27 | 27 / 31 / 27 | 0 / 0 / 0 (-2 to +1) |
| 100000 | 27 / 31 / 27 | 28 / 31 / 28 | 0 / 0 / 0 (-1 to +3) |
| 1000000 | 34 / 34 / 35 | 34 / 34 / 36 | 0 / 0 / 0 (-9 to +21) |

At 1000000 the window's empty control rises with the reset window (34 / 34 / 35 ns against 27 ns at 10 objects), so the
rise is in the window, not in the reset. Three earlier runs of the same design (host load up to 0.4) gave a 1000000 residual
of 0, -3 and -11 ns, with round ranges of -19 to +19 ns.

Two checks on the cause, both with the matched control:

- **Cache flush (64 MB written before each window, 3 runs):** the windows are 51 to 88 ns at every count and noisy (ranges to
  150 ns). The reset sits about +10 ns above the scratch control at 10 objects and at 1000000 alike; no count trend beyond the
  noise.
- **Capacity fixed at 1000000, fill of 10, 100000 or 1000000 (3 runs):** the 10-object window is 27 ns with the large
  capacity, and the 1000000-fill window is 46 to 57 ns. The rise follows the memory the fill writes (about 16 MB), not the
  Vec's capacity.

## Cause

The reset does no work that depends on the object count: it moves the generation on and clears the list, visiting no object
and allocating nothing. Against a matched control (the same window after the same fill, with a count-independent reset),
the reset minus the control is 0 ns at 10, 10000, 100000 and 1000000 objects. The earlier 8 to 16 ns rise at 1000000 was
the window's fixed cost: after a fill that writes about 16 MB, the window's own clock reads and entry are slower, whether the
window resets or not. Cache and TLB state left by the fill is the cause the evidence supports. The allocator state was not
measured separately; the reset allocates nothing (the tests), and the fixed-capacity run shows that capacity does not set the rise.
Page faults were not measured with a counter: the fill, which touches the pages, is outside the window.

## Fix

The region needs no change: the reset visits no object and allocates nothing, so the design holds. The measurement was
corrected: the warm-up, and a scratch control with the same call in the same state, so the residual is matched.

## Status

Status is done, resolution completed. All three criteria are verified: the first by the matched residual above (0 ns at every
count, inside the round spread), the second by the tests, the third by the tables. Caveat: the host was at load 0.3 to 0.8
on 4 cores during the final runs, and it was not verified idle.
