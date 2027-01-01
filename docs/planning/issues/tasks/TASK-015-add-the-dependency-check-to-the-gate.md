---
id: TASK-015
type: task
title: "Add the dependency check to the gate"
status: ready
resolution: null
priority: high
story: STORY-006
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0002-dependency-sovereignty.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-015: Add the dependency check to the gate

## Description

Fail the gate on any workspace dependency that is not a Gaia package or Blood's std. Seed a third-party dependency in a test to prove the check fails.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
