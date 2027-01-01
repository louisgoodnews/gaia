---
id: TASK-027
type: task
title: "Build the M1 scene"
status: done
resolution: completed
priority: high
story: STORY-008
milestone: MS-002
blocked_by: []
blocks: [TASK-020, TASK-023]
relates_to: [TASK-019, TASK-018, TASK-021, TASK-022]
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-027: Build the M1 scene

## Description

The milestone's scene does not exist yet, and TASK-020 and TASK-023 both run on it. Build the scripted M1 scene in a
package `gaia.scene` (crates/scene/): a fixed set of entities in a `gaia.phoebe` world, a scripted input log that
kicks entities at fixed frames, and the systems that advance the world, each with a system manifest (TASK-021).
The scene must be deterministic and entirely integer or fixed-point.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] The scene runs for a fixed number of frames and returns the world and the per-step hashes
- [ ] The scripted input log is fixed in the source, so every run uses the same inputs
- [ ] A manifest for each system, which the `manifests` gate step accepts
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered in `crates/scene` (gaia.scene): 4096 entities in a gaia.phoebe world, a fixed input script (a kick every 20 frames, 30 kicks), two systems with manifests (`apply_kicks`, `move_entities`), and `run_scene()` returning the final world and one hash per frame over 600 frames. Phoebe's world gained public accessors (`position_at`, `velocity_at`, `set_position`, `set_velocity`). The per-frame zero-allocation claim holds for the two systems, but not for the whole run, because `hash_world` allocates a buffer each step (recorded in the scene README). Start positions are all at the origin, so the bound reset is covered only by a unit test.

## Notes

Depends on the phoebe loop (TASK-019) and the ledger (TASK-022), both merged. Entity count: 4096, the size used in the
baseline (TASK-017), so measurements stay comparable.
