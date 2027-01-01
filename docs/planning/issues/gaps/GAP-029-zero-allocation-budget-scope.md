---
id: GAP-029
type: gap
title: "Is the zero-allocation budget per frame or per run?"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: EPIC-021
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-029, TASK-038, TASK-039]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# GAP-029: Is the zero-allocation budget per frame or per run?

## Current state

TASK-029 ticked its budget criterion on a per-frame reading. A full run still makes 7 setup allocations (the world's digest list, the frame order, the input and hash buffers and the trace vector), and the test's expected count was changed from 5 to 7 in scene_tests.blood during the integration. The ledger's per-frame work is outside the budget (TASK-038).

## Desired state

One recorded scope for the budget, with the reason: per frame, or per run with a stated fixed setup count. And a decision on whether the 7-setup count is accepted.

## Decision

Decided by an agent, on the project owner's standing acceptance of agent recommendations. This gap records the decision only; no code or test is changed here.

### The budget is per frame: it covers the stepping loop, and the run's setup is outside it

The zero-allocation budget applies to the stepping loop: the frames that `run_frames` (and the ledger's `frame_work` loop) run, each frame's systems included. The test scope is the loop call itself, under `@budget(max_heap_allocs: 0)`, which traps on any heap allocation across all its frames. Zero in total over the loop implies zero in every frame, so this is the per-frame rule stated as a test. Outside the budget are the run's setup (building the start world, the input and hash buffers, the frame order, the trace) and the run's return value. Those allocate a fixed number of times, before the first frame, and the count is pinned exactly.

Reasons:
- Vision 6.9 and the frame-time budget are about frame-time predictability. A frame that allocates can stall at any point, and its cost depends on the allocator's state, so that cost is hidden from the frame budget. A one-off setup before the first frame does not change any frame's time, so it does not break the vision's purpose.
- The vision's own wording is per frame: "A frame does not allocate: the `@budget(max_heap_allocs: 0)` test passes" (VISION section 3.1, the measurement paragraph). RECOMMENDATIONS-MEASURE (GAP-009 update) and TASK-029's Resolution both say the budget is stated "for the stepping loop rather than for the whole run".
- A per-run reading with no setup allowance cannot be met by a run that returns a world and a trace. Moving the 7 setup allocations to the caller would only move them; the world's position and velocity lists and the trace are the scene's state and output. So the only per-run reading that is achievable is a per-run reading with a fixed setup count, and that is what the per-frame scope together with the pinned setup count already enforces.

### Answers

1. **Scope:** per frame, measured as zero heap allocations over the stepping loop (`run_frames` over all frames, and the ledger's `frame_work` loop), under `@budget(max_heap_allocs: 0)`. The run's setup and return value are outside it.
2. **Setup count:** the full scene run makes 7 setup allocations (`run_scene`, `RUN_SETUP_ALLOCS`) and a full ledger run makes 11 (`LEDGER_RUN_ALLOCS`: 7 setup plus 4 for the ledger's reserved storage). Both are outside the per-frame budget. The 7 is accepted. It is a fixed number that does not grow with frames or records, and it does not change frame time. Reducing it would need caller-owned state and would change `run_scene`'s signature, which is not worth it for a one-off cost.
3. **Expected count:** `RUN_SETUP_ALLOCS = 7` is already a named constant with its reason in a doc comment in `crates/scene/scene_tests.blood`. Keep it as an exact assertion (`==`, not `<=`), so that any new allocation in setup is noticed. No test changes.

### What the scene test should assert after this decision

- `frames_without_allocation` (budget over the full loop): zero faults. Unchanged.
- `run_scene` allocates exactly `RUN_SETUP_ALLOCS` (7). Unchanged; the doc comment already states the reason. The name of this test says "the same count whatever the frames", which the current test does not check: it runs one frame count only. That claim holds by the code (the setup is not in the loop), but it is not yet tested. See the follow-ups.

### Effect on STORY-015 and EPIC-015

Under this decision the criterion "The zero-allocation budget holds for a full scene run" is met in its scoped form: every frame of the full run allocates nothing (the budget test over all 600 frames passes), and the run's setup is a fixed, pinned 7. The literal reading, that `run_scene` as a whole makes zero allocations, is not met and is not the decision's scope. The criterion text should be amended to say which scope it means (follow-up).

### Evidence used

- `crates/scene/scene_tests.blood`: `RUN_SETUP_ALLOCS = 7`, the `@budget(max_heap_allocs: 0)` loop test, and the exact-count test. `crates/scene/ledger_alloc_tests.blood`: `LEDGER_RUN_ALLOCS = 11`, the same count at 600 and 1200 frames.
- `crates/scene/scene.blood` (`run_frames`, `run_scene`) and `crates/scene/world.blood` (`start_world`): read to confirm the setup is outside the loop.
- `crates/phoebe`: no `@budget` use; the budget is only in the scene, ledger and bench packages (`crates/core/scene_bench.blood` also has one).
- `docs/vision/VISION.md` section 3 (measurement paragraph) and section 6.9; `docs/engine/RECOMMENDATIONS-MEASURE.md` (GAP-009 and its update); `docs/engine/RECOMMENDATIONS-DESIGN.md` (line 184: `max_heap_allocs: 0` as the frame check).
- Planning records: TASK-029 (Resolution), TASK-038 and TASK-041 (counts), STORY-015 and EPIC-015 (criteria).
- Ran, uncached (`BLOOD_NO_VERDICT_CACHE=1 blood test crates/scene`): 38 of 38 pass. The allocation tests (`-k allocat`): 7 of 7 pass; `-k run_scene`: 1 of 1 passes.

### What is unverified

- The exact split of the 7 setup allocations is taken from the comments in `scene_tests.blood`, not re-derived from the allocator. Only the total (7) was measured.
- The ledger's 11 was taken from its test comment and was not re-run here.
- Whether a future frame-count change in `run_frames` keeps the setup count: the current test covers one frame count only (`FRAMES`).
- Whether the scene's per-frame budget holds under `--release` builds: the budget was checked in the default (`--dev`) lane only.
- TASK-029's Resolution and RECOMMENDATIONS-MEASURE still say the run's setup is 5. The test has said 7 since the integration (see Current state). Those documents are stale; they are not edited here.

### Follow-ups

- Amend STORY-015 and EPIC-015 criterion text to state the scope: "zero heap allocations per frame across the stepping loop of a full scene run; the run's setup is a fixed, pinned count (7)". Planning files are not edited here.
- Correct the stale setup count (5) in TASK-029's Resolution and in `docs/engine/RECOMMENDATIONS-MEASURE.md` (GAP-009 update) to 7.
- Give `run_frames` a frame-count parameter (or add a second caller) so that `scene_tests.blood` can assert that the setup count is the same at two frame counts, as `ledger_alloc_tests.blood` already does.
- Run the per-frame budget test under `--release` once, so the scope is checked in the optimised lane too.
