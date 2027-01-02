---
id: BUG-009
type: bug
title: "Make event overflow deterministic and bound sorting cost"
status: open
resolution: null
severity: major
priority: medium
story: STORY-031
task: TASK-043
milestone: MS-009
blocked_by: []
blocks: [STORY-038]
relates_to: [TASK-048, TASK-045]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/104, https://github.com/louisgoodnews/gaia/issues/104#issuecomment-8302093690, crates/region/event_stream.blood, crates/region/event_freeze.blood, docs/adr/0011-causal-event-streams.md]
commits: []
pull_requests: []
labels: [events, determinism, performance]
created: 2027-01-02
updated: 2027-01-02
---

# BUG-009: Make event overflow deterministic and bound sorting cost

## Observed behaviour

RingDrop evicts by arrival order before canonicalisation, so identical over-capacity producer sets can retain different facts. Error overflow may expose an order-dependent accepted prefix. Insertion sort is quadratic for reversed input; equal producer keys can be ambiguous.

## Expected behaviour

A deterministic simulation has explicit bounded overflow semantics that cannot silently make results depend on producer order. Sorting is demonstrably bounded at supported capacities, with zero allocations after pre-sizing.

## Steps to reproduce

1. Emit the same set of more than capacity facts in two producer orders.
2. Freeze/canonicalise and compare the surviving identities and drop counts.
3. Benchmark ordered, reversed and shuffled 128- and 4096-element streams.

## Environment

04aa4f9, Blood 0.0.24, release native benchmark. Existing sort candidate measured reverse 4096 emit/sort/read/reset at 85.36 ms versus 1.35 ms; not a merged benchmark or isolated sort cost.

## Root cause

Arrival-order eviction precedes canonical ordering; insertion sort has quadratic worst-case moves.

## Acceptance criteria

- [ ] Obtain an explicit overflow policy decision (canonical retention, enforced canonical emission or cold-edge-only RingDrop); fail closed on Error overflow and reject or resolve duplicate keys.
- [ ] Exercise zero, one, exact and exceeded capacities, frame and persistent streams, permutation and repeated freeze/reset cycles; compare surviving facts, drop counts and eligible causal hashes.
- [ ] Adopt and measure bounded in-place sorting, with ordered fast path, adversarial workloads and zero warm allocations.
- [ ] Run debug/release tests, full gate and document the ADR 0011 implications.

## Resolution

Open. Nine selected native tests passed on the sort candidate; the overflow decision and real integration are still open. Sorting alone cannot fix evicted facts.
