---
id: STORY-024
type: story
title: "Measure the frame-digest cost against the budget"
status: done
resolution: completed
priority: medium
epic: EPIC-009
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [STORY-022, STORY-021, GAP-022, GAP-021, TASK-049]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---
# STORY-024: Measure the frame-digest cost against the budget

## Summary

STORY-022 added per-system digests and did not time them. Measure the frame with the new digests against the loop frame, interleaved, and record the result against the 16.67 ms budget base (GAP-022).

## Acceptance criteria

- [x] The frame cost with digests is measured in interleaved rounds, with median and spread, and the ledger's share against the loop is recorded.
- [x] The result is set against the 16.67 ms fixed-step budget base, with a pass or fail stated.
- [x] If the digests change the ledger's time materially compared with STORY-021's figure, the change is recorded in LEDGER-FAULT-LOCALISATION.md.

## Outcome

**Pass.** The ledger costs a median of 203 µs a frame on the M2 scene (worst of 15 interleaved rounds: 324 µs), which is
1.22 percent of the 16.67 ms fixed-step frame (worst 1.95 percent), against the 5 percent budget of 833 µs. The ledger
is about 111 percent of the scene's own loop frame (191 µs, no ledger); that share is the diagnostic, not the test.

The per-system digests did not change the ledger's time materially. Against a pre-digest control on the same loop
(same session), the digest cost on the ledger frame is a median of about 19 µs a frame (IQR 4 to 73 µs), 0.1 percent of the
budget frame. The 131 µs of STORY-021 and today's figures differ for reasons that are not the digests. The criterion on
recording a material change is therefore met by the record that no material change was found.

Full method, medians, spread, machine and what is not measured: docs/engine/LEDGER-FAULT-LOCALISATION.md, section
"Cost of the ledger with the digests (STORY-024)".
