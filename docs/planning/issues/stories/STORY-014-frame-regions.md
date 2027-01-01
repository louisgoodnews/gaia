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

## Cause

Controls were separate temporary programs, not committed; windows were unwarmed unless stated.
- **Freeing the cleared storage in the window:** ruled out. Reset minus an empty window in the same state has a median of
  0 to +1 ns at every count (round differences -3 to +4), so the reset does no measurable work beyond the window.
- **Cache state left by the fill:** supported. With a 2000000-push flush before the window, the empty window costs 83 to
  108 ns at every count (round medians), and the reset 84 to 117 ns at 1000000. A cold window is slow at any count.
- **Timer overhead after the fill:** the empty window (two clock reads only) has a median of 43 to 55 ns after a 1000000
  fill, against 27 to 28 ns at 10 objects (unwarmed, two controlled runs). The rise is in the window, not in the reset.
- **Warm-up:** two untimed clock reads before the window bring the 1000000 window to about 35 ns. Clock reads alone restore
  the clock path; resetting a scratch region alone does not.
- **Bench setup in the loop:** fill and bookkeeping are outside the timed pair; the control shows nothing else inside it.

The cause is the memory state left by writing 16 MB of objects, which slows the window's fixed cost (the clock reads and the
window entry). The reset's own work visits no object and does not depend on the count.

## Fix

The region needs no change: the reset already visits no object and allocates nothing, so the design holds. The measurement
was corrected (warm-up, paired control). The warm-up removes most of the rise but not all of it: the 1000000 reset is 8 to 16 ns above
the 10-object reset in runs 1 to 3, while its control window rises 24 to 28 ns in runs 1 and 3. The reset's own cost is not
shown to grow with the count, but the absolute reset time is not flat within these runs.

## Status

Status is in-progress. The first criterion (independence of count) is not verified: the absolute reset time still rises by
8 to 16 ns at 1000000 objects, and three runs on a shared host do not separate that from window effects. The second and third
criteria are verified by the tests and the tables above. Next: measure on an idle host with more rounds, or measure with a
control that does not depend on the fill's memory state.
