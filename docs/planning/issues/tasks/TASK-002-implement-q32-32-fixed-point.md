---
id: TASK-002
type: task
title: "Implement Q32.32 fixed-point"
status: blocked
resolution: null
priority: high
story: STORY-001
milestone: MS-001
blocked_by: [TASK-001]
blocks: [TASK-003]
relates_to: []
duplicate_of: null
references: [docs/adr/0003-fixed-point-numerics.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-002: Implement Q32.32 fixed-point

## Description

Implement the fixed type in crates/core with add, subtract, multiply (128-bit intermediate), divide and square root. Test against a reference model with property tests.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
