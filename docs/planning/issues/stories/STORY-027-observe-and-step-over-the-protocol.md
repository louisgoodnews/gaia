---
id: STORY-027
type: story
title: "Observe and step over the protocol"
status: done
resolution: completed
priority: medium
epic: EPIC-023
milestone: MS-008
blocked_by: [EPIC-022]
blocks: []
relates_to: [EPIC-023]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-027: Observe and step over the protocol

## Summary

Listing systems, stepping and reading the ledger over the protocol.

## Acceptance criteria

- [x] An agent lists the systems and manifests of a running scene through the protocol.
- [x] An agent steps the scene through the protocol, and the result matches a direct run.
- [x] An agent reads frame ledger records through the protocol, and the result matches the ledger's own read.

## Notes

- Commands, each a schema file in `crates/protocol/schema/`, a request and response in `crates/protocol/<command>.blood`, and a
  dispatch arm in `crates/protocol/dispatch.blood`. Each is at version 1, its first version, recorded in
  `crates/protocol/schema/lock.toml`:
  - `list_systems` (version 1): one system per call, by `index` in run order. The response gives `count`, the ledger `id`, and the
    manifest fields `name`, `owns`, `reads`, `writes`, `observed_writes`, `budget_us`, `determinism`. The fields are scalars, because the
    schema format has no list type; a caller lists the systems by calling for each index below `count`.
  - `step` (version 1): advances the session's scene by `frames` (at least one; zero is refused with `NoFrames`). The response gives the
    last frame's number and its state hash as 64 hex digits.
  - `read_frames` (version 1): the ledger records that overlap `[from, to)`, one per call by `index`, with `count`, the first frame, the frame
    count, and the previous and own record hashes as hex. It reads the ledger's own `records_in_range`.
- The commands run on a `Session` (`crates/protocol/session.blood`) that the protocol holds: the scene's world, loop buffers and
  frame ledger. `Session.step_frame` steps the scene with the scene's own `run_system`, and appends each frame to the ledger. The scene's
  systems and manifest fields are `scene_systems()` in `crates/scene/systems.blood`. No scene behaviour changed: the trace, the pinned hashes
  and the fault score are the same tests that passed before.
- Refusals added: `NoSuchSystem`, `NoFrames`, `NoSuchRecord`, `Failed` (a step or hex failure while the command ran).
- The protocol package now depends on `gaia.scene`, `gaia.ledger` and `gaia.phoebe`, and holds the `Scheduler` capability that the scene
  requires. Granting it is a build requirement, not the rights model (STORY-028).
- Evidence: `crates/protocol/list_systems_tests.blood` (the protocol's list equals `scene_systems()`, and the manifest values equal
  `kick.manifest` and `motion.manifest`; an index past the end is refused), `crates/protocol/step_tests.blood` (one-frame steps and one
  600-frame request give the `run_scene` trace's hash at each frame; zero frames is refused), and
  `crates/protocol/read_frames_tests.blood` (the protocol's records for `[0, 600)` equal `records_in_range`; a sub-range reads the two
  overlapping records). `dispatch_tests.blood` refuses an unknown version for each new command. A mutation that changed the expected
  frame in the one-request test failed the suite, and the file was restored.
