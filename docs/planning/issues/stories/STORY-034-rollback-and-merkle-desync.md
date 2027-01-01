---
id: STORY-034
type: story
title: "Rollback and Merkle desync"
status: done
resolution: completed
priority: medium
epic: EPIC-030
milestone: MS-006
blocked_by: []
blocks: []
relates_to: [EPIC-030]
duplicate_of: null
references: [docs/vision/VISION.md, docs/decisions/DEC-017-chunked-merkle-before-rollback.md]
commits: [16c195f, bdc75d6]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---
# STORY-034: Rollback and Merkle desync

## Summary

Rollback over the M2 scene, and desync detection through the Merkle roots.

## Acceptance criteria

- [x] The epic's acceptance criteria for this part are met.

## Resolution

Completed. `merkle_root_into` and `merkle_diff` name a one-value desync through the chunked Merkle root. `snapshot_world` and `restore_world` roll a wrong M2 kick back to the scripted run. `hash_world_into` is unchanged. Phoebe passed 103 tests and the scene passed 86 on bdc75d6.
