---
id: EPIC-025
type: epic
title: "CLI parity with the protocol"
status: done
resolution: completed
priority: medium
milestone: MS-008
blocked_by: [EPIC-022]
blocks: []
relates_to: [STORY-029]
duplicate_of: null
references: [docs/vision/VISION.md, docs/planning/issues/gaps/GAP-018-the-agent-control-milestone-has-draft-criteria-and-no-protoc.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-025: CLI parity with the protocol

## Summary

Every action of the gaia command has a protocol command with the same effect. A test fails when a CLI action has no protocol command, so parity cannot drift. Today the command has one action, which prints the banner.

## Acceptance criteria

- [x] Every gaia command action has a protocol command with the same effect.
- [x] A test fails when a CLI action has no protocol counterpart.
- [x] The banner action has a protocol command that returns the same text.
