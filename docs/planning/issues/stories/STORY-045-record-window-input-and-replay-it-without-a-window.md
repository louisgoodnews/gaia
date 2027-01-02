---
id: STORY-045
type: story
title: "Record window input and replay it without a window"
status: backlog
resolution: null
priority: high
epic: EPIC-035
milestone: MS-010
blocked_by: [STORY-003]
blocks: []
relates_to: [STORY-044, STORY-038, STORY-039, GAP-005]
duplicate_of: null
references: [docs/planning/milestones/MS-010-m10-ui.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: [ui, input, replay]
created: 2027-01-02
updated: 2027-01-02
---

# STORY-045: Record window input and replay it without a window

## User story

As a person driving the scene, I want real pointer and keyboard actions recorded as deterministic frame inputs so that the same run can be reproduced headlessly.

## Acceptance criteria

- [ ] Route actual window key and pointer events through the declared adapter into ordered frame inputs; wall-clock and compositor details do not enter the state hash.
- [ ] Record the exact input log, run without the window using the same execution path, and compare all per-step hashes byte-for-byte; cover input ordering and a negative divergence control.
- [ ] Document compositor/fixture and run permitted integration tests and full gate.

## Notes

No text entry or replacement of M5 window/input scope. Coordinate with the portable trace and lineage work; final acceptance needs the M5 host input path, but headless fixtures can be built earlier.

## Resolution

Open.
