---
id: TASK-020
type: task
title: "Matching-hash test across two contexts"
status: done
resolution: completed
priority: high
story: STORY-008
milestone: MS-002
blocked_by: [TASK-018, TASK-019, TASK-027]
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
# TASK-020: Matching-hash test across two contexts

## Description

Run the scripted M2 scene under the default and replay contexts, and fail if any per-step hash differs.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered in `crates/scene` (`contexts.blood`, `replay_tests.blood`): the default run goes through the capability contexts of gaia.themis, and the replay run re-runs the same scene from the recorded input log. Per-step hashes match at every frame, and the trace equals `run_scene`'s. A one-unit change to the kick at frame 100 gives first divergence at frame 100 (negative control). Limits: the systems reach positions and velocities through gaia.phoebe's accessors, not Themis's column access, and the motion system needs two contexts because Themis allows one read and one write per context. The contexts differ only in their input source, since there is no scheduler yet. The compile-fail check for an undeclared read is manual.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
