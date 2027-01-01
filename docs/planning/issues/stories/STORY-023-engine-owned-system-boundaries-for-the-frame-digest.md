---
id: STORY-023
type: story
title: "Engine-owned system boundaries for the frame digest"
status: done
resolution: completed
priority: medium
epic: EPIC-009
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [STORY-022, GAP-025]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-023: Engine-owned system boundaries for the frame digest

## Summary

The scene closes each system's digest itself, and the loop runs all systems in one function. Move the boundary into the engine: the loop opens and closes a digest around each system, so no scene code can forget it or name the wrong system.

## Acceptance criteria

- [x] The loop, not the scene, opens and closes each system's digest, and a system cannot skip it.
- [x] A scene that never closes a digest fails in a test rather than silently keeping it in the world's list.
- [x] The TASK-023 fault score stays at 20 of 20 and the two-writer tests still pass.

## Outcome

Completed on `task/story-023-ep9`. The loop runs each system by its ledger id (`gaia.phoebe.step`, `step_into`, `run`,
`replay` take an order of ids and a dispatch function). For each system it opens the digest, runs the system, refuses the
step if the system closed or took a digest itself (`DigestMisrouted`), then closes the digest under the id it ran the
system as. A step also refuses to start while digests are untaken (`DigestsNotTaken`), so none pile up in the world's
list; `run` clears them after each step. The scene supplies only the system bodies (`run_system`, `run_system_with_fault`,
`tw_run_system`), and no scene closes a digest.

Evidence:
- Criterion 1: `crates/phoebe/loop_digest_tests.blood` (the loop closes one digest per system, in schedule order, under
  each id; a write is attributed to the id it ran under; a system that closes its own digest is refused), and
  `crates/scene/scene_tests.blood` ("the loop closes each scene system's digest, under its ledger id, in step order").
- Criterion 2: `loop_digest_tests.blood` ("a step whose digests were not taken is refused before the world changes") and
  `scene_tests.blood` ("a scene that never takes its digests is refused at the next frame"). The loop does the closing,
  so a scene cannot leave a digest open by construction; the failure this criterion guards against is pinned through
  the untaken-digest refusal.
- Criterion 3: the TASK-023 fault score is 20 of 20 (`fault_tests.blood`, run uncached), the two-writer tests pass, and
  the trace and state hashes are unchanged (scene hash, replay and budget tests pass). The per-step digest list keeps its
  capacity, so the reused-buffer allocation budget still holds.
