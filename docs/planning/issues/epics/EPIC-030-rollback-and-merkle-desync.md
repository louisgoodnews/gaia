---
id: EPIC-030
type: epic
title: "Rollback and Merkle desync"
status: done
resolution: completed
priority: medium
milestone: MS-006
blocked_by: []
blocks: [EPIC-019, EPIC-031, STORY-019, STORY-035]
relates_to: [STORY-034]
duplicate_of: null
references: [docs/vision/VISION.md, docs/planning/issues/gaps/GAP-012-the-per-step-hash-is-not-an-incremental-merkle-root.md, docs/decisions/DEC-017-chunked-merkle-before-rollback.md]
commits: [16c195f, bdc75d6]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---
# EPIC-030: Rollback and Merkle desync

## Summary

Rollback runs over the M2 scene, and desyncs are detected through the Merkle roots. These are the two exit lines of MS-006. Vision section 11 places that milestone on 6.3.

## Acceptance criteria

- [x] Rollback runs over the M2 scene.
- [x] Desyncs are detected through the Merkle roots.

## Notes

Matchmaking is out of scope (MS-006). GAP-012 is accepted: keep the whole-world hash, and add a chunked Merkle root at M6 after measuring write density. That decision sets the mechanism for the second exit line. It does not add an exit line.

## Resolution

Completed by STORY-034. The chunked Merkle root names a one-value desync, and a snapshot restores a wrong M2 kick onto the scripted run. The whole-world hash is unchanged.
