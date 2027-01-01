---
id: TASK-012
type: task
title: "Write the gpak v0 specification"
status: done
resolution: completed
priority: medium
story: STORY-005
milestone: MS-001
blocked_by: []
blocks: [TASK-014]
relates_to: []
duplicate_of: null
references: [docs/adr/0007-gpak-content-addressed-container.md, docs/engine/CONTRACT.md, docs/engine/gpak-v0.md]
commits: [3ff18c6]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-012: Write the gpak v0 specification

## Description

Write docs/engine/gpak-v0.md with the byte layout, index, alignment, section types, raw codec and test vectors.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Completed. docs/engine/gpak-v0.md pins the version 0 header, the 64-byte index, the raw codec, the manifest, the reader checks, gaia inspect, and the two test vectors.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
The byte layout, reader checks and test vectors are in [docs/engine/gpak-v0.md](../../engine/gpak-v0.md), for TASK-014 to implement.
