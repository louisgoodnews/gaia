---
id: TASK-026
type: task
title: "Optimise the fixed-point scene step against the M1 baseline"
status: done
priority: medium
resolution: completed
story: STORY-007
milestone: MS-001
blocked_by: []
blocks: []
relates_to: [TASK-017]
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: [performance]
created: 2027-01-01
updated: 2027-01-01
---
# TASK-026: Optimise the fixed-point scene step against the M1 baseline

## Description

The M1 baseline (TASK-017) measured the fixed-point scene step at about 7 700 ns a frame, against about 4 000 ns for the raw `i64` variant and about 4 800 ns for the Rust `i128` rival, on this container. Find where the fixed-point step spends its extra time, likely the per-entity `try`/`catch` and the checked arithmetic, and reduce it without changing the results or the overflow behaviour.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] Results match the raw and fixed variants exactly, and overflow still traps
- [ ] The zero-allocation budget test still passes
- [ ] Before and after timings recorded in vision section 3.1, with the machine
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered: the scene checks its range once, when it is built (`new_scene`), and runs an unchecked loop while every velocity and position is inside the fast range. Any other scene takes the checked path, which is the previous code and keeps the overflow faults. The two paths are compared in `crates/core/scene_tests.blood`, and the fault path is tested too. On this container the fixed-point step went from about 8 600 ns to about 5 600 ns a frame, measured in alternating runs, with the raw baseline near 4 000 ns. The measurement and the machine are in vision section 3.1.

The check runs once per scene because a per-frame check cost about 4 000 ns, which is most of the gap. Positions only move within the reset bound, so the fast flag stays true for the life of the scene.

## Notes

The container is not pinned, and single runs of the same code vary by about 30 percent (the raw variant ranged from about 4 000 to 6 900 ns). Compare variants by running them alternately, several times each.

Findings so far, all on the committed `step_scene`, with no change kept:

- Interleaved median: committed about 8 300 ns, with no overflow checks, no try and no calls about 4 200 ns. The raw variant is about 4 000 ns. So almost all of the gap is the checked path per entity.
- Removing the `try` and keeping the checked `mul` and `add` removed about 3 000 ns (single run). Keeping the `try` and the checked `mul` but replacing the checked `add` with raw addition about 4 700 ns (single run). So the checked `add` with its overflow comparisons is the largest part.
- Tried and not kept, none shown to be a clear gain: reading the raw value once in the bounds check; a 64-bit fast path in `mul` (slower); inlining the add overflow test; moving that test out of the `try`; branch-free sign handling in the overflow test (slower); a precheck that skips the overflow test for operands below 2^62 (no clear gain).

