---
id: TASK-021
type: task
title: "System manifests checked in CI"
status: in-progress
resolution: null
priority: high
story: STORY-009
milestone: MS-002
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/engine/CONTRACT.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-021: System manifests checked in CI

## Description

Give each system a manifest with its reads, writes, budget and determinism class. CI checks them and catches five seeded violations, with no alarm on five clean systems.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
