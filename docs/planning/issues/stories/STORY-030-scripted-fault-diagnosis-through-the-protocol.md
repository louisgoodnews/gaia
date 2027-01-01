---
id: STORY-030
type: story
title: "Scripted fault diagnosis through the protocol"
status: backlog
resolution: null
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

- [ ] A scripted agent names the correct system and frame for at least 18 of the 20 seeded faults, using only the protocol.
- [ ] During the diagnosis, a command outside the agent's rights is refused and logged.
- [ ] The procedure is recorded before scoring, as in docs/engine/FAULT-PROCEDURE.md.
