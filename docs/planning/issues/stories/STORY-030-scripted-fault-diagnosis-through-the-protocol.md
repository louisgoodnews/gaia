---
id: STORY-030
type: story
title: "Scripted fault diagnosis through the protocol"
status: done
resolution: completed
priority: medium
epic: EPIC-026
milestone: MS-008
blocked_by: [EPIC-023, EPIC-024]
blocks: []
relates_to: [EPIC-026]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-030: Scripted fault diagnosis through the protocol

## Summary

The scripted fault diagnosis through the protocol, scored under a fixed procedure.

## Acceptance criteria

- [x] A scripted agent names the correct system and frame for at least 18 of the 20 seeded faults, using only the protocol.
- [x] During the diagnosis, a command outside the agent's rights is refused and logged.
- [x] The procedure is recorded before scoring, as in docs/engine/FAULT-PROCEDURE.md.

## Evidence

- Procedure: docs/engine/FAULT-PROTOCOL-PROCEDURE.md, committed (c03489c) before any scoring run.
- Score: 20 of 20 seeded faults named by frame and system through the protocol alone (pass mark 18), with the result recorded in
  section 9 of that record (commit 58ad2a6). The test `the protocol diagnosis names at least 18 of the 20 seeded faults, and the
  same result twice` runs the score twice.
- Refusal: the observer's step is refused as `NotPermitted { command: Step }` and logged in `Session.refusals`, in
  `crates/protocol/diagnosis_tests.blood` and in the per-diagnosis rights probe.
- Code: commit 9b59980 (`crates/protocol`: read_frame command, fault-aware session, client, scripted agent, scorer).
