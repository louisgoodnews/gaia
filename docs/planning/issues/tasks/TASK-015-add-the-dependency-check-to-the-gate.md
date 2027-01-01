---
id: TASK-015
type: task
title: "Add the dependency check to the gate"
status: done
resolution: completed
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

Delivered: `scripts/deps/check_deps.py` fails the gate's new `deps` step when a package depends on anything that is not a Gaia package in the workspace. That covers Blood's pkg/ packages and third-party code. Blood's std needs no manifest entry. Six unit tests cover it. The real workspace passes. A seeded `uint` dependency in a scratch copy fails both the check and the gate.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
