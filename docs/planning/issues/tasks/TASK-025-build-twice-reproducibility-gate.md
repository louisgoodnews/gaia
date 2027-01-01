---
id: TASK-025
type: task
title: "Build-twice reproducibility gate"
status: done
resolution: completed
priority: medium
story: STORY-011
milestone: MS-004
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: [f8d8849]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-025: Build-twice reproducibility gate

## Description

Build each product twice in clean sandboxes and compare. Inject a timestamp and confirm the gate names it; confirm a clean build is not flagged.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Delivered: `scripts/repro/gate.py` builds a product twice in clean sandboxes and compares the bytes. An injected `timestamp.txt` fails and the message names it; a clean build passes. A hidden clock fails with `hidden input`. The `repro` step in `scripts/ci/ci.py` runs the unit tests, and `scripts/check.sh --fast` passed.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
