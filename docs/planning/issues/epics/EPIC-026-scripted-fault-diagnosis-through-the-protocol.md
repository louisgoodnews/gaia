---
id: EPIC-026
type: epic
title: "Scripted fault diagnosis through the protocol"
status: done
resolution: completed
priority: medium
milestone: MS-008
blocked_by: [EPIC-023, EPIC-024]
blocks: []
relates_to: [STORY-030]
duplicate_of: null
references: [docs/vision/VISION.md, docs/planning/issues/gaps/GAP-018-the-agent-control-milestone-has-draft-criteria-and-no-protoc.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-026: Scripted fault diagnosis through the protocol

## Summary

A scripted agent finds and explains seeded faults through the protocol alone, and the protocol refuses any command outside its rights during the diagnosis. The scripted procedure is fixed before it is scored, as in M2. A language-model run is a later addition, once the scripted result stands.

## Acceptance criteria

- [x] A scripted agent names the correct system and frame for at least 18 of the 20 seeded faults, using only the protocol.
- [x] During the diagnosis, a command outside the agent's rights is refused and logged.
- [x] The procedure is recorded before scoring, as in docs/engine/FAULT-PROCEDURE.md.
