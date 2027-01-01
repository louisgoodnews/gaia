# gaia.scene

The scripted M1 scene of [vision 11](../../docs/vision/VISION.md#11-milestones): 4096 entities in a `gaia.phoebe`
world, advanced for 600 frames (ten seconds at 60 fps) by a fixed input script. Every run uses the same start state
and the same inputs, so two runs give the same hash at every frame. All state is Q32.32 raw `i64`.

| Item | File | Role |
|------|------|------|
| `ENTITY_COUNT`, `FRAMES`, `start_world` | `world.blood` | The start state, from the fixed pattern of the TASK-017 baseline. |
| `scripted_inputs`, `kick_input` | `inputs.blood` | The input log: a kick every 20 frames, on an entity picked by a fixed formula. |
| `apply_kicks` | `kick.blood`, `kick.manifest` | The kick system: adds each kick to its target's velocity, clamped. |
| `move_entities` | `motion.blood`, `motion.manifest` | The motion system: moves each entity by its velocity; a position past the bound resets to the origin. |
| `advance` | `scene.blood` | One frame: the kick system, then the motion system. The loop calls it once per frame. |
| `run_scene`, `SceneRun` | `scene.blood` | The entry point: runs the frames, returns the final world and the trace of one hash per frame. |

The systems reach entity state only through the accessors of `gaia.phoebe.World` (`position_at`, `velocity_at`,
`set_position`, `set_velocity`). Each system has a manifest, which the `manifests` gate step checks.

The frame body allocates nothing: `scene_tests.blood` runs the two systems under `@budget(max_heap_allocs: 0)`. The
loop's hashing does allocate (`hash_world` builds a byte buffer each step), so a full `run_scene` call does not meet
that budget. Removing that allocation is a change to `gaia.phoebe`, not to this package.
