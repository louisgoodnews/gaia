---
id: STORY-029
type: story
title: "CLI parity with the protocol"
status: backlog
resolution: null
priority: medium
epic: EPIC-025
milestone: MS-008
blocked_by: [EPIC-022]
blocks: []
relates_to: [EPIC-025]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-029: CLI parity with the protocol

## Summary

Protocol commands for each gaia CLI action, and the parity test.

## Acceptance criteria

- [ ] Every gaia command action has a protocol command with the same effect.
- [ ] A test fails when a CLI action has no protocol counterpart.
- [ ] The banner action has a protocol command that returns the same text.
