---
id: TASK-030
type: task
title: "Post-M3 performance optimisation"
status: done
resolution: completed
priority: medium
story: STORY-016
milestone: MS-004
blocked_by: []
blocks: []
relates_to: [TASK-029]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: [6d3c661]
pull_requests: []
labels: [performance]
created: 2027-01-01
updated: 2027-01-01
---
# TASK-030: Post-M3 performance optimisation

## Description

After M3, measure and reduce the cost of the entity store: stale-handle checks on the hot path, the cost of the phase freeze, and the frame-region reset. Keep the vision 6.2 success tests passing.

## Definition of done

- [x] The store's hot-path cost (handle lookup, freeze, region reset) is measured on the scene, in interleaved runs
- [x] Each optimisation keeps the vision 6.2 success tests passing
- [x] Any change in a measured figure is recorded in the vision or the relevant doc
- [x] The gate passes

## Resolution

No optimisation was taken. No reduction was taken.

The hot path was not rewritten. The stale-handle check is slower than a live-flag load, and that gap is the check itself: removing it would accept a stale handle. The frozen read was not slower than the direct check. The reset residual does not grow with the object count. No other layout was measured, so none was applied.

**Command.** `blood run --release gaia.hotbench.main`, with `BLOOD_TOOLCHAIN=0.0.24`. `blood --version` printed `blood 0.0.24 (store vintage #e480e909)`.

**Machine.** `uname -srm` printed `Linux 7.3.7-arch1-1 x86_64`.

**Method.** One process, nine rounds, 200 samples a window. Each round runs every window once, and the window order rotates with the round. A store sample is one sweep of 4096 live lookups, the M2 scene's entity count. A region sample is one reset. The number below is the median of the nine round medians. The spread is the minimum and maximum of those nine. Store times are nanoseconds per sweep, not per lookup. Dividing by 4096 is only a reading of that sweep.

The tool prints `toolchain=blood 0.0.24` and ended with `checksum=30034800`.

**Handle lookup.** `checked` is `Store.is_live`. `plain` is the same sweep with the generation compare left out. Both take the true branch on this store: every handle is live at generation 0.

| Round | checked | plain | checked − plain |
|---|---:|---:|---:|
| 1 | 11956 | 4930 | 7026 |
| 2 | 8102 | 3743 | 4359 |
| 3 | 8403 | 3458 | 4945 |
| 4 | 10309 | 4232 | 6077 |
| 5 | 10322 | 4239 | 6083 |
| 6 | 8721 | 3589 | 5132 |
| 7 | 8099 | 3331 | 4768 |
| 8 | 18162 | 8374 | 9788 |
| 9 | 9868 | 4096 | 5772 |

Median of round medians: checked 9868 ns (8099 to 18162), plain 4096 ns (3331 to 8374). Paired difference, checked minus plain: median 5772 ns per sweep (4359 to 9788), about 1.41 ns per lookup. The check was slower in every round. Round 8 was slow for every store window together; the paired gap stayed positive.

**Phase freeze.** `frozen` is `Frozen.is_live` over the same 4096 handles. `freeze` is taken once before the clock, which is how a phase holds one borrow. The difference is frozen minus checked in the same round.

| Round | frozen | frozen − checked |
|---|---:|---:|
| 1 | 9785 | −2171 |
| 2 | 7442 | −660 |
| 3 | 6630 | −1773 |
| 4 | 8436 | −1873 |
| 5 | 8438 | −1884 |
| 6 | 7133 | −1588 |
| 7 | 6623 | −1476 |
| 8 | 15400 | −2762 |
| 9 | 8076 | −1792 |

Median of round medians: frozen 8076 ns (6623 to 15400). Paired difference: median −1792 ns per sweep (−2762 to −660), about −0.44 ns per lookup. The frozen read was faster in every round. This run does not show a cost to add on the read path. Both paths call `Store.is_live`. Nothing was removed.

**Frame-region reset.** Same three windows as `tools/regionbench`: reset, scratch-reset, empty-window, at 10, 10000, 100000 and 1000000 objects. That tool was not changed. The residual is reset minus scratch-reset in the same round. Vision 6.2 (c) still requires the reset time not to depend on the count. The existing zero-allocation reset test is unchanged.

| Objects | reset median (spread) | scratch median (spread) | residual median (spread) |
|---|---|---|---|
| 10 | 27 (22 to 33) | 25 (22 to 32) | 0 (−1 to 2) |
| 10000 | 31 (23 to 39) | 27 (25 to 32) | 2 (−4 to 14) |
| 100000 | 34 (27 to 39) | 25 (21 to 30) | 8 (2 to 16) |
| 1000000 | 33 (30 to 39) | 31 (22 to 34) | 4 (−3 to 8) |

The residual does not grow with the count: 1000000 is not above 100000. A few nanoseconds at 100000 sits inside the empty-window noise at that count (round medians 20 to 35 ns). No change to `reset`.

No published vision figure was a nanosecond count, so vision 6.2 was not edited. STORY-014's earlier 0 ns residual is a different run of `tools/regionbench` and is left as that run's record.

## Notes

Follows M3 (Store). Measurements on this machine are noisy; the figures above are paired inside one run. EPIC-014 is done, so `blocked_by` stays empty. No reduction was taken.
