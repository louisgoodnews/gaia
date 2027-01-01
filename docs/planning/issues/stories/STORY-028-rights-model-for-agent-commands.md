---
id: STORY-028
type: story
title: "Rights model for agent commands"
status: backlog
resolution: null
priority: medium
epic: EPIC-024
milestone: MS-008
blocked_by: [EPIC-022]
blocks: []
relates_to: [EPIC-024]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-028: Rights model for agent commands

## Summary

Declared agent rights and the refusal of commands outside them.

## Acceptance criteria

- [ ] Each agent's rights are declared, and the protocol reads them before any command runs.
- [ ] A command outside an agent's rights is refused, with a test for each command.
- [ ] A refused command changes nothing in the scene.
