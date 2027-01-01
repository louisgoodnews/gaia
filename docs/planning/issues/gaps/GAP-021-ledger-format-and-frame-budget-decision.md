---
id: GAP-021
type: gap
title: "Choose the ledger fault-localisation format and the frame budget"
status: accepted
resolution: accepted
priority: high
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: [GAP-003]
relates_to: [GAP-003, GAP-010, TASK-028, TASK-023]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-021: Choose the ledger fault-localisation format and the frame budget

## Current state

TASK-028 (docs/engine/LEDGER-FAULT-LOCALISATION.md) recommends option C, a per-system value digest: it scores 20 of 20 on the TASK-023 fault set, against 10 for the current ledger, at 16 more bytes per frame and no measurable time cost. Adopting it changes the ledger format to version 2. Separately, the ledger already exceeds the 5 percent frame-time budget on the M2 scene, at about 83 microseconds per frame against about 6 for the systems.

## Desired state

A recorded decision on two questions:
1. Whether to adopt option C, or another option from TASK-028, and the format version that goes with it.
2. How to handle the frame-time overrun: accept it for now, make the state hash incremental, or sample the hash.

## Decision

Decided by an agent, on the project owner's standing acceptance of agent recommendations. This gap records the decision only; nothing is implemented here.

### 1. Adopt option C: a per-system value digest, ledger format version 2

Adopt option C of TASK-028 (`proto/task-028-c-system-digest`, commit `c9ab22d`) as ledger format version 2. Each system fact gains a 64-bit digest of the values that system wrote in the frame, taken at the world's write path. The state hash is unchanged. The query names the first system, in step order, whose digest differs from the reference. When a frame differs and no system digest does, the query returns that frame and names no system. GAP-026 dropped the Position-writer fallback this decision first recorded. `FORMAT_VERSION` becomes 2, so a version 1 reader rejects version 2 records.

Reasons:
- **Fault score.** Run on the branch this session: the digest query scores 20 of 20 (`score_table`), and the TASK-023 query scores 10 of 20 on the same ledger, as TASK-028 reported.
- **Bytes.** Eight more bytes per system per frame: 87.3 to 103.3 bytes a frame for the two-system scene. Checked by arithmetic against the record layout in `FRAME-LEDGER.md`; the 6168-byte probe was not re-run.
- **Time.** Measured (see the table below). The digest adds no difference that is distinguishable from noise.
- **Alternatives.** A (a second full hash each frame) costs about 81 µs more per TASK-028 and is rejected on that cost; not re-timed. B-count scores 20 of 20 but records a count, which is weaker evidence than the value; B-bitset scores 17 of 20 (TASK-028, not re-run). Neither is adopted.
- **What it commits the project to.** A new record layout (version 2), a fold on every world write, and an attribution rule: the first differing system in step order is the writer. When a frame differs and no system digest does, the query returns that frame and names no system (GAP-026).

Condition: the branch's digests are kept per component (`take_velocity_digest`, `take_position_digest`), not per system. This is correct for the M2 scene only because each component has one writer there. Implementation must attribute each digest to the system that is running, and must test a case where two systems write one component. Until then the decision is limited to this scene.

### 2. Frame-time overrun: accept it for now; the fix is to reuse the step's hash

Accept the overrun until the follow-up below is implemented. Neither of the other two options is chosen:
- **Not incremental.** The loop's hash (`hash_world`, in `crates/phoebe/hash.blood`) covers every entity's position and velocity, and motion writes every entity every frame (`crates/scene/motion.blood`). Every chunk is dirty every frame, so an incremental Merkle root saves nothing in this scene.
- **Not sampled.** Sampling makes the first differing frame approximate. The vision's success test needs the exact frame. The loop's own trace already gives the exact frame for all 20 faults: the test "each fault first changes the run at its own frame" passes on main.

The preferred follow-up is to use the `Hash` that `step` already returns (the loop's per-frame hash) as the ledger's state hash, so the ledger does not hash the positions a second time. This is not prototyped and is not measured.

Budget carried until that is implemented: the ledger on the M2 scene adds about 210 µs a frame (paired median 213 µs for the current ledger and 210 µs for option C, over three rounds). The loop frame with its trace hash is about 193 µs a frame, so the ledger is about 110 percent of it. That is over the 5 percent budget on the loop-frame base, and the overrun is accepted on that basis. Option C may add up to about 5 µs a frame; no other ledger hashing may be added. On a 60 Hz frame (16.7 ms) the same cost is about 1.3 percent. The vision does not say which base it means. This decision does not adopt the 60 Hz base, and the owner should confirm the base (see the follow-up list).

### Evidence and measurements

Measured on this container (4 cores, noisy). Three interleaved rounds, `blood bench --samples 9`, `crates/scene/ledger_bench.blood` from the option C branch, run on a copy of `main` (current ledger) and on a copy of the option C branch. Median of three, with range:

| Tree | Loop with trace hash (600 frames) | Loop with full ledger (600 frames) | Ledger per frame (paired) |
|---|---|---|---|
| main (current ledger) | 115.8 ms (111.7 to 116.3) | 242.7 ms (239.6 to 243.6) | 213 µs (211 to 213) |
| option C | 117.0 ms (116.4 to 117.7) | 242.3 ms (241.4 to 243.4) | 210 µs (206 to 211) |

Other evidence used:
- The TASK-028 figures in `docs/engine/LEDGER-FAULT-LOCALISATION.md`, checked against the branches above for option C's score and the fault table.
- `crates/ledger` and `crates/scene` on `main`, and `scripts/check.sh --fast` on this branch before the edit (all stages passed).

### What remains unverified

- **The 83 µs figure in TASK-028 is not reproduced.** The run here gives about 210 µs a frame for the ledger. The cause is unknown. TASK-028 may have timed only the hash.
- The 6 µs "systems alone" figure is not in any TASK-028 branch and was not re-measured.
- Option C's per-component digests have not been tested with two writers on one component.
- The value-replacing fault argument for C over B-count is argued from the design and was not run.
- Options A and B were not re-scored or re-timed in this session.
- The reuse-of-step-hash option has no cost or score measurement. Its cost is assumed small from the measured loop, not shown.
- The 6168-byte probe was not re-run; the 103.3-byte figure is arithmetic.
- TASK-028 and the ledger's volume note call the 4096-entity scene "M1" and "M2". This decision treats them as the same scene. The labels should be checked.
- The base of the 5 percent budget (loop frame or 60 Hz frame) is the owner's call.

### Follow-up work

- Attribute digests to the running system in the world's write path, and test two systems writing one component.
- Implement format version 2: `FORMAT_VERSION` 2, 8 bytes per system fact, the volume test and the layout in `docs/engine/FRAME-LEDGER.md`.
- Prototype the step-hash reuse as the ledger's state hash. Check the digest query still scores 20 of 20, and measure the ledger's time against the 5 percent budget.
- Re-run the TASK-023 procedure on format version 2 and record the score against the target of 18 (GAP-003).
- Owner to confirm the base of the 5 percent frame-time budget (vision section 6.9, and GAP-010).

## Notes

The project owner has asked for the decision to be made by an agent. The agent must state which measurements it relied on and what remains unmeasured (the incremental hash is not measured; the value-replacing fault is argued, not run).
