---
id: TASK-049
type: task
title: "Reproduce and enforce the ledger frame budget"
status: ready
resolution: null
priority: high
story: STORY-024
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-010, GAP-022, GAP-024, GAP-027, TASK-029, TASK-041]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/9, https://github.com/louisgoodnews/gaia/issues/9#issuecomment-8301465120, docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: []
pull_requests: []
labels: [performance, ledger]
created: 2027-01-02
updated: 2027-01-02
---

# TASK-049: Reproduce and enforce the ledger frame budget

## Description

Follow up STORY-024 on current format-3 ledger, caller-owned buffers and later causal metadata. The owner confirmed the denominator is the full 60 Hz frame (16.666… ms); 5% is 833.33 microseconds. Report loop-relative share separately. Existing measurements compare a shared container, not reference machines.

## Definition of done

- [ ] Use pinned Blood, repeated interleaved release rounds at 4096 and 16384 entities; record median, spread, worst paired round, CPU/OS/compiler/fixture and raw commands.
- [ ] Report loop, complete state hash, digests, encode/seal, copies and ledger overhead separately; run negative controls and clarify noise/negative deltas. Include causal overhead when integrated.
- [ ] State pass/fail against 833.33 microseconds and loop-relative share; implement a reproducible fail-closed budget check with documented noise/threshold policy, not a single noisy observation.
- [ ] Preserve trace/hash and fault-localisation equivalence; run full gate, update measurement docs.

## Notes

A native benchmark patch in #9 recorded paired medians 3.38 and 148.97 microseconds at the two scales (worst 8.47 and 416.78 microseconds), not a merged or reproducible-machine claim. No new measurement is asserted here.

## Resolution

Open; review and verify the candidate in #9.
