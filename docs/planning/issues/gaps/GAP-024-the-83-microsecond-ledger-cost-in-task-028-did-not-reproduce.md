---
id: GAP-024
type: gap
title: "The 83 microsecond ledger cost in TASK-028 did not reproduce"
status: accepted
resolution: accepted
priority: high
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-021, TASK-028]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-024: The 83 microsecond ledger cost in TASK-028 did not reproduce

## Current state

TASK-028 reported the ledger at about 83 microseconds a frame. GAP-021 measured about 210 microseconds over three interleaved rounds. The cause is unknown: TASK-028 may have timed only the hash, or the machine differed.

## Desired state

The cause of the difference, and one measured ledger cost that the budget decision can rely on.

## Decision

Decided by an agent, on the project owner's standing acceptance of agent recommendations. This gap records the decision only; nothing is implemented here.

### The 83 microsecond figure is not reproduced in absolute terms; its share of the loop is

The most likely cause is that TASK-028 and this container ran at different speeds. The container's own variation between runs is larger than the gap. The 83 figure is consistent with the ledger's share of the loop, not with its absolute cost here. GAP-021's 210 microsecond figure is not reproduced either: it is above the largest paired round observed here (141 microseconds).

### Measurement

`crates/scene/split_bench.blood`, a throwaway bench on a scratch copy of `main` (`git archive`, not committed). It runs the same 600-frame scene in four modes, in separate `blood bench --samples 9` invocations, with the order rotated each round. Eleven rounds. Per frame, in microseconds:

| Mode | Median | Range over 11 rounds |
|---|---|---|
| Loop only (step, systems, the loop's trace hash) | 282 | 274 to 386 |
| Loop plus a copy of the positions into a `Vec<Fixed>` | 291 | 274 to 385 |
| Loop plus the positions hash (state hash only, no records) | 401 | 392 to 458 |
| Full ledger (`run_with_ledger`) | 414 | 408 to 418 |

Paired within each round (the mode minus the loop only in the same round):

| Difference | Median | Range |
|---|---|---|
| Copy only | −1 | −80 to +109 |
| Positions hash only | 119 | 16 to 154 |
| Full ledger | 132 | 24 to 141 |
| Full ledger minus positions hash | 11 | −40 to +23 |

The full ledger is about 0.46 times the loop (median; 0.43 in TASK-028).

### Candidates separated

- **TASK-028 timed only the hash.** Not the main cause. The positions hash is about 90 percent of the full ledger, so timing only the hash would under-report by about 10 percent. Record sealing, frame facts and appends add about 11 microseconds.
- **The positions copy.** Negligible (within noise).
- **Host speed.** The main cause, most likely. The loop alone is 282 microseconds here, and TASK-028 reported about 195. The ratio is 1.45. TASK-028's 83 microseconds times 1.45 is about 120, which matches the 119 to 132 measured here.
- **GAP-021's 210 microseconds.** Not reproduced. Its loop figure (115.8 ms a run) sits at the fast end of this container's range, and its full-ledger figure (242.7 ms) is close to the full-ledger median here (about 248 ms). A control run of the option C bench on this container gave a loop of 200 ms and then 119 ms for the same code, and a full-ledger run of 166 ms (faster than that loop), so invocations separated in time cannot be compared at the microsecond level on this container. The paired within-round figures above are the only usable measure.

### Decision for the budget

The ledger's cost used for GAP-022 is **132 microseconds a frame (paired median over 11 rounds; range 24 to 141)**. That is the figure to rely on, not 83 or 210.

### What remains unverified

- The raw output of TASK-028 was not available: the host, the blood version, and which modes it timed are not recorded in the branches. The cause above is the most likely explanation, not a confirmed one.
- Eleven rounds on a noisy 4-core container. The spread is about 2 to 1 in the loop alone, and the paired ranges are wide (16 to 154 microseconds for the hash).
- Only the 4096-entity scene was measured.
- The split bench and its scratch copy are not committed; the numbers above are the record.

### Follow-up work

- Record the loop and ledger figures above in `docs/engine/LEDGER-FAULT-LOCALISATION.md` as a correction, with the round count and ranges.
- Put a paired, within-round measurement into the ledger benchmark (`crates/scene/ledger_bench.blood` on the format version 2 branch) so that future figures are comparable.
- If a fixed machine becomes available, repeat the split bench there with the same rounds, so that the absolute figure can be stated for a reference machine (vision principle 10).
