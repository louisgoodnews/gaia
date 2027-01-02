---
id: GAP-027
type: gap
title: "Can the ledger's state hash reuse the loop's per-frame hash?"
status: resolved
resolution: delivered
priority: high
area: engine
epic: EPIC-009
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-021, GAP-024, STORY-024]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-027: Can the ledger's state hash reuse the loop's per-frame hash?

## Current state

GAP-021 prefers reusing the loop's step hash as the ledger's state hash, so positions are not hashed twice. It is not prototyped, and its cost and effect on the fault score are unmeasured.

## Desired state

A prototype and measurement of the reuse, and a decision on whether to adopt it, with the fault score kept at 20 of 20.

## Decision

Adopt. The ledger's state hash should be the `Hash` that `step` already returns (the loop's per-frame hash), not a second
BLAKE3 over the positions. The ledger then pays only for its append, about 0.5 µs a frame, where it pays about 85 µs a
frame today. The fault query still scores 20 of 20 on the reuse prototype.

This gap records the decision and the evidence. It does not change `main`. The change is a follow-up (below), and it
carries two conditions: the ledger's format version moves, and `docs/engine/FRAME-LEDGER.md` is corrected, because the
state hash's meaning changes.

### 1. What the loop's hash covers, and where it is taken

- **The loop's step hash** (`hash_world_into`, `crates/phoebe/hash.blood`): BLAKE3-256 over the tick (8 bytes), the
  entity count (8 bytes), then for each entity its raw position and raw velocity (8 bytes each). At 4096 entities that
  is 65,552 bytes.
- **The ledger's state hash** (`positions_hash`, `crates/ledger/state.blood`): BLAKE3-256 over the raw position of each
  entity, in entity order. At 4096 entities that is 32,768 bytes.
- **Same positions:** yes. Both hash the same raw i64 bits (`to_raw(p).to_u64()` in the ledger, `w.pos[i].to_u64()` in
  the loop), in the same entity order.
- **Different bytes:** the loop's hash also covers the tick, the entity count and the velocities. So the reused value
  is not equal to `positions_hash` of the same run. It is a hash of a superset of the state. The ledger's state hash
  would change meaning, not only its cost.
- **Same point in the frame:** yes. In `run_with_ledger` (`crates/scene/fault_ledger.blood`) the ledger hashes the
  positions after `step` returns. The loop hashes inside `step_into`, after the system (including any injected fault)
  and before `take_digests`. Both see the same world.

### 2. Prototype

Throwaway branch `proto/gap-027-reuse-step-hash`, commit `676e69f`. It is local only and was not pushed. `run_with_ledger`
takes `h.bytes` from `step`. The previous path is kept as `run_with_ledger_hashed` for the comparison. The timing
benches are `crates/scene/gap027_bench.blood` on that branch. Nothing from it is on this branch.

### 3. Fault query

The scene and ledger test suites were run on the prototype, uncached: 41 of 41 pass, including:
- "the per-system digest query names 20 of the 20 faults" (20 of 20, no missed faults, at most 3 query calls);
- "each fault first changes the run at its own frame" (all 20 first-divergence frames are the fault frames);
- the velocity and position localisation tests (frames 3 and 12, kick and motion systems);
- "the TASK-023 state-only procedure still names 10 of the 20 faults" (still 10 of 20).

The two-writer scene (`crates/scene/two_writer.blood`) still calls `positions_hash` on the prototype. Its tests pass,
but they do not exercise the reuse.

### 4. Ledger cost per frame, before and after

The ledger's cost is measured as its own work, in separate benches: `bench_ledger_hash_only` (the positions copy and
BLAKE3 over 32 KB, per frame) and `bench_ledger_append_only` (the frame fact and append, per frame). Each run is the
600-frame scene. Nine rounds, each with the three benches in a rotated order, `blood bench --samples 9 --json`.
Median of the nine rounds, with the min and max. Microseconds per frame:

| Ledger work | Median | Min | Max |
|---|---|---|---|
| Positions copy and hash (removed by reuse) | 84.7 | 81.5 | 147.2 |
| Frame fact and append (kept) | 0.51 | 0.44 | 1.29 |
| **Ledger, before (hash plus append)** | **85.5** | **82.8** | **147.9** |
| **Ledger, after reuse (append only)** | **0.51** | **0.44** | **1.29** |
| Loop frame with its trace hash, same rounds | 279.6 | 263.7 | 375.8 |

- **Share of the loop frame** (paired within a round, median): 31.0 percent before, 0.18 percent after.
- **Share of the 16.67 ms fixed step:** 0.51 percent before, 0.003 percent after.
- **The 5 percent budget on the loop-frame base:** over before (31 percent), within after (0.18 percent). On the 60 Hz
  base both are within.
- **Hashing bytes per frame** (the loop's and the ledger's together): 98,320 before (65,552 plus 32,768), 65,552 after.

Why the micro-benches, and not whole runs: I also timed whole 600-frame runs in 15 rounds, as separate invocations of
the loop alone, the ledger with the positions hash, and the ledger with reuse. The paired differences ranged from about
−130 to +186 µs a frame. The loop alone ranged from 157 to 245 ms a run between invocations on this container, which is
larger than the 50 ms a run the positions hash costs. So whole-run invocations cannot resolve the ledger's cost here.
The split above isolates the work. Its 85 µs agrees with the 82 µs positions hash alone in GAP-021 and with the 83 µs in
TASK-028. It does not reconcile the 131 µs and 210 µs whole-run figures in GAP-024 and GAP-021; those stay as recorded.

### Reasons

- **Cost:** it removes about 85 µs a frame, 99 percent of the ledger's cost, and halves the frame's hashing bytes.
  It is the only option on the table that brings the ledger within the 5 percent budget on the loop-frame base.
- **Score:** unchanged, 20 of 20, and the TASK-023 state-only procedure is unchanged at 10 of 20.
- **One hash per frame:** the ledger's state hash would equal the trace hash of the same frame, so a fault's first
  difference in the ledger and in the trace is the same value. Today the ledger and the trace hash different things.
- **State:** the reused hash covers velocities as well as positions. That is closer to the frame's full state.
- **No layout change:** the field stays 32 bytes, so the record size is unchanged.

### Risks and conditions

- **The field means something else.** `FRAME-LEDGER.md` says the state hash is BLAKE3 over positions. Records written
  with the two meanings differ for the same run. Bump `FORMAT_VERSION` to 3 when adopting, and correct the table row.
  No ledger is stored on disk yet, so nothing recorded under version 2 needs to be read again.
- **Coupling.** The ledger then depends on the loop's hash. If a future loop path stops hashing, the ledger must hash
  again. `FrameFact.state_hash` already takes the hash as input, so the ledger does not change; only its caller does.
- **Positions-only hash is no longer used by the scene.** `positions_hash` stays for `crates/ledger/volume_tests.blood`
  and for the two-writer scene until the follow-up moves them.

### What is unverified

- The two-writer scene, and the end-to-end scene on `main`, were not run with the reuse on a branch that merges it. Only
  the prototype branch was run.
- Whole-run timing of the reuse was not measured reliably on this container (see above). The cost figures are the
  isolated ledger work, 9 rounds, on a container with 4 cores and a load of about 7 to 8 from other processes.
- The benches swallow errors with `catch`, so a failing run would show as a fast sample. Correctness rests on the test
  results above, not on the bench output.
- The loop frame in the split uses `step` with a per-call buffer, as `run_with_ledger` does. A loop that reuses one
  hash buffer (`step_into`, TASK-029) is faster, but that saving belongs to the loop, not the ledger. Not measured.
- Whether any fault that changes velocity but not position is localised to a different frame under the loop's hash.
  The 20-fault table does not include one; the test does not show it.
- The 5 percent budget's base (loop frame or 60 Hz frame) is still the owner's call (GAP-021).
- The three whole-run figures (83, 131, 210 µs) are still not explained.

### Follow-up

- Implement the reuse on a branch from `main`: `run_with_ledger` and `two_writer.blood` take the step's `Hash`. Keep
  `positions_hash` only where a test still needs it.
- Bump `FORMAT_VERSION` to 3. Update `FRAME-LEDGER.md` (the state-hash row and the volume note) and
  `LEDGER-FAULT-LOCALISATION.md`.
- Run the full scene and ledger suites, the two-writer tests, and `scripts/check.sh --fast` on that branch.
- Add the ledger-only split (hash and append, paired within rounds) to `crates/scene/ledger_bench.blood`, so later
  figures are comparable (GAP-024 follow-up).
- Decide whether the loop's hash buffer should be reused in the fault harness (`step_into`). Measure it separately.
- The owner confirms the base of the 5 percent frame-time budget.

## Resolution

Delivered by TASK-037 (the loop's step hash as the ledger state hash).
