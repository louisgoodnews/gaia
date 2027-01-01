---
id: STORY-023
type: story
title: "Engine-owned system boundaries for the frame digest"
status: ready
resolution: null
priority: medium
epic: EPIC-009
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [STORY-022, GAP-025]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-023: Engine-owned system boundaries for the frame digest

## Summary

The scene closes each system's digest itself, and the loop runs all systems in one function. Move the boundary into the engine: the loop opens and closes a digest around each system, so no scene code can forget it or name the wrong system.

## Acceptance criteria

- [ ] The loop, not the scene, opens and closes each system's digest, and a system cannot skip it.
- [ ] A scene that never closes a digest fails in a test rather than silently keeping it in the world's list.
- [ ] The TASK-023 fault score stays at 20 of 20 and the two-writer tests still pass.
