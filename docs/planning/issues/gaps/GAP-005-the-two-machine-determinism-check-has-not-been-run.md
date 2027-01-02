---
id: GAP-005
type: gap
title: "The two-machine determinism check has not been run"
status: open
resolution: null
priority: medium
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-024, EPIC-010, STORY-039]
duplicate_of: null
references: [docs/vision/VISION.md, https://github.com/louisgoodnews/gaia/issues/11]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---

# GAP-005: The two-machine determinism check has not been run

## Current state

Ordered collections are checked for one machine, with 1 to 4 chunks (TASK-024). The success test needs the M2 scene on two machines with different core counts and matching per-step hashes.

## Desired state

Matching per-step hashes on two machines with different core counts (EPIC-010).

## Notes

Needs a second machine. The same test can then run on any pair.

## Review follow-up (2027-01-02)

Compare the same pinned revision, Blood toolchain, fixture and all 600 ordered frame hashes on two independent machines with differing core counts; attach the traces, SHA-256 digests and environment details to #11. A same-machine test or fingerprint alone is not the required two-machine result. STORY-039 tracks the proposed portable export.
