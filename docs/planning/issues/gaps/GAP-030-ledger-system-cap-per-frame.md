---
id: GAP-030
type: gap
title: "Should the ledger cap the systems per frame at four?"
status: open
resolution: null
priority: medium
area: engine
epic: EPIC-021
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-038, TASK-041]
duplicate_of: null
references: [docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-030: Should the ledger cap the systems per frame at four?

## Current state

TASK-038 stores each frame's systems inline, as a fixed array of MAX_FRAME_SYSTEMS = 4. with_system traps on a fifth system. The scene has two systems, and the ledger documentation expects at most three, so nothing hits the cap today. The cap is a new hard limit that the earlier design did not have.

## Desired state

A recorded decision: keep the cap at four, raise it to a stated number, or remove it (for example, run-owned storage for systems as well as records, as TASK-041 does for records). The decision must say what a scene with more systems than the cap does, and whether the record bytes change.

## Decision

Not yet decided. An agent is to decide and record the decision and its reasons here.
