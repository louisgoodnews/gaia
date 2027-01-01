---
id: GAP-022
type: gap
title: "Which base does the 5 percent frame-time budget use?"
status: accepted
resolution: accepted
priority: high
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-010, GAP-021, TASK-029]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-022: Which base does the 5 percent frame-time budget use?

## Current state

The budget is 5 percent of a frame (vision 6.9). GAP-021 measured the ledger against the loop frame (about 193 microseconds, with its trace hash). Against a 60 Hz frame (16.7 milliseconds) the ledger is far inside the budget. The two bases give opposite answers.

## Desired state

One recorded base for the budget, with the reason, and the measurement that applies it.

## Decision

Explicitly confirmed by the project owner on 2027-01-01 during review issue #9.

### The base is the fixed-step frame, 1/60 second (16.67 ms)

The 5 percent budget is 833 microseconds a frame against that base. The share of the scene's own loop frame is kept as a diagnostic in the report, not as the pass or fail test.

Reasons:
- Vision 6.9 states the budget as "ledger overhead stays under 5% of frame time when it is on", and names the risk as the ledger becoming the bottleneck. A bottleneck is measured against the frame the engine must finish in time. The engine's frame is the fixed step: 60 frames a second, `STEP_RAW` = 1/60 s (`crates/phoebe/world.blood`).
- Section 4, principle 6 requires each module to declare its expected frame-time cost. A module's frame-time cost is read against the frame, not against another module's cost.
- The loop-frame base measures the ledger against the simulation's own cost. Every speed-up of the step (TASK-026, TASK-029) would shrink the ledger's allowance, so the ledger would fail with no change to its code. That rewards a slower step, which is the wrong incentive.

### What the ledger costs against that base

On the M2 scene, on this container, the ledger's cost is about 132 microseconds a frame: the median of 11 interleaved rounds of paired differences, with a range of 24 to 141 microseconds. That is 0.8 percent of 16.67 ms (range 0.1 to 0.85 percent). **It passes**, with about six times headroom at the worst round observed. GAP-021's single figure of 210 microseconds is 1.3 percent and also passes. About 119 microseconds of the ledger is the positions hash (GAP-024).

### Limits of this decision

- The check is weak at this scene. The whole M2 loop frame is about 282 microseconds, under 2 percent of the deadline. A ledger that grew to about 800 microseconds would still pass. The ledger's cost scales with the entity count (the positions hash covers every entity). The check against the deadline would first fail at about 26,000 entities, by linear extrapolation from 4,096. That scale was not measured.
- The decision uses the fixed step because no rendering exists yet. When a render frame exists, the full frame should be the base, and the check becomes easier to pass.

Evidence used: the split benchmark in GAP-024 (`loop_only`, `loop_state_hash`, `full_ledger`, 11 rounds) and the vision text in 6.9, section 4 principle 6 and the TASK-029 description.

### What remains unverified

- The cost at other entity counts beyond the measured 4,096 and 16,384, and at any render frame, is not measured.
- The per-frame cost is from this container, which is noisy (see GAP-024). The absolute figure may move by about 1.5 times between runs. The pass margin is large enough that a 1.5 times change would not change the result.

### Follow-up work

- Write the base and its formula into the frame report, and record the loop-relative share beside it as a diagnostic.
- Measure the ledger's share at 4,096 and 16,384 entities, to check the linear extrapolation before the budget is used for larger scenes.
- When a render frame exists, re-state the base as the full frame.
- Re-measure after the step-hash reuse prototype (GAP-021 follow-up) on the same base.


## Measured follow-up (STORY-024)

The paired release benchmark at 4,096 and 16,384 entities and the canonical step-hash-reuse
prototype are recorded in [the measurement report](../../../engine/LEDGER-FAULT-LOCALISATION.md).
The legacy 16,384-entity median passed, but one paired round exceeded the budget. Reuse
passed all observed rounds. This is not a reference-machine or render-frame guarantee.
