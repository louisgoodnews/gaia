---
id: EPIC-024
type: epic
title: "Rights model for agent commands"
status: done
resolution: completed
priority: medium
milestone: MS-008
blocked_by: [EPIC-022]
blocks: []
relates_to: [STORY-028]
duplicate_of: null
references: [docs/vision/VISION.md, docs/planning/issues/gaps/GAP-018-the-agent-control-milestone-has-draft-criteria-and-no-protoc.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-024: Rights model for agent commands

## Summary

Each agent has declared rights. A protocol command outside those rights is refused, and the refusal is tested for every command. Giving an agent control of a scene is a security surface, so the rights are tested, not assumed.

## Acceptance criteria

- [x] Each agent's rights are declared, and the protocol reads them before any command runs.
- [x] A command outside an agent's rights is refused, with a test for each command.
- [x] A refused command changes nothing in the scene.
