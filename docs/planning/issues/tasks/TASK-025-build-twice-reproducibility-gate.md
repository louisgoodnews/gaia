---
id: TASK-025
type: task
title: "Build-twice reproducibility gate"
status: ready
resolution: null
priority: medium
story: STORY-011
milestone: MS-004
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-025: Build-twice reproducibility gate

## Description

Build each product twice in clean sandboxes and compare. Inject a timestamp and confirm the gate names it; confirm a clean build is not flagged.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
