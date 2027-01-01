# gaia.scene

The scripted M2 scene of [vision 11](../../docs/vision/VISION.md#11-milestones): 4096 entities in a `gaia.phoebe`
world, advanced for 600 frames (ten seconds at 60 fps) by a fixed input script. Every run uses the same start state
and the same inputs, so two runs give the same hash at every frame. All state is Q32.32 raw `i64`.

| Item | File | Role |
|------|------|------|
| `ENTITY_COUNT`, `FRAMES`, `start_world` | `world.blood` | The start state, from the fixed pattern of the TASK-017 baseline. |
| `scripted_inputs`, `kick_input` | `inputs.blood` | The input log: a kick every 20 frames, on an entity picked by a fixed formula. |
| `apply_kicks` | `kick.blood`, `kick.manifest` | The kick system: adds each kick to its target's velocity, clamped. |
| `move_entities` | `motion.blood`, `motion.manifest` | The motion system: moves each entity by its velocity; a position past the bound resets to the origin. |
| `frame_order`, `run_system` | `scene.blood` | The frame's systems by ledger id, kick then motion; `run_system` runs one of them. The loop calls it once per system per frame and owns each system's digest. |
| `run_scene`, `SceneRun` | `scene.blood` | The entry point: runs the frames, returns the final world and the trace of one hash per frame. |
| `kick_context`, `motion_velocity_context`, `motion_position_context` | `contexts.blood` | The `gaia.themis` contexts each system is given. |
| `read_velocity`, `write_velocity`, `read_position`, `write_position` | `contexts.blood` | The gates: the only way a system reaches a component, typed by its context. |

The systems reach entity state only through the gates in `contexts.blood`, which call the accessors of
`gaia.phoebe.World` (`position_at`, `velocity_at`, `set_position`, `set_velocity`). Each gate takes a `gaia.themis.Ctx`
whose type names the declaration it needs, so a system that reads a component it did not declare does not type-check.
The kick system takes one context (read and write Velocity). Themis allows one read and one write per context, so the
motion system takes two: one reads Velocity, one reads and writes Position. Each system has a manifest, which the
`manifests` gate step checks.

The default context is the `gaia.themis` wiring above, run by `gaia.phoebe.run`. The replay context is
`gaia.phoebe.replay` on the input log a default run recorded. `replay_tests.blood` checks that the two give the same hash
at every frame, and a one-raw change to one input is reported at its own frame by `first_divergence`.

The frame body allocates nothing: `scene_tests.blood` runs the two systems under `@budget(max_heap_allocs: 0)`. The
loop's hashing allocates nothing per step once `run` owns its buffer, and `hash_tests.blood` checks one step with a
reused buffer under the same budget. A full `run_scene` call still allocates 614 times (measured, TASK-029): 600 are the
per-frame input vectors that `scripted_inputs` builds, and about 14 are the world, the run's buffers and the log's growth.
The input vectors are the caller's, so a full run does not meet a zero-allocation budget yet.
`hash_tests.blood` also checks the loop's hash against the committed byte layout at every frame of the scene.

## Fault injection (TASK-023)

The fault fixtures are test-only models. They run the scene's own `apply_kicks` and `move_entities`, then write one
fault after the system it belongs to. The scene's normal code path is unchanged.

| Item | File | Role |
|------|------|------|
| `Fault`, `FaultKind`, `fault_table`, `fault_system` | `fault_model.blood` | The 20 faults (10 velocity, 10 position) and their ground truth: the system and the frame. |
| `run_system_with_fault`, `kick_with_fault`, `motion_with_fault` | `fault_inject.blood` | One faulted system, run by the loop under its id. |
| `run_with_ledger`, `LedgerRun` | `fault_ledger.blood` | Runs the frames and writes a `gaia.ledger` frame ledger, one frame fact per step. |
| `localise`, `Answer` | `fault_query.blood` | The scripted query procedure: three ledger query calls per fault. Names the first system in step order whose own digest differs from the clean run (format version 2). |
| `localise_by_state` | `fault_query.blood` | The TASK-023 procedure, kept for comparison: it names the Position writer, which is motion for every fault. |
| `score_table`, `score_with`, `Score` | `fault_score.blood` | Scores a procedure against the ground truth. `score_table` uses `localise` and scores 20 of 20. |

The procedure is a scripted stand-in for an agent. It is not an LLM agent, and its score does not measure one. The
ledger hashes Position only, so a velocity fault is seen first in the position it moves. The per-system digest names
the system that wrote the value: the kick system for a velocity fault, the motion system for a position fault. See
`fault_tests.blood` for the measured scores.

## Two writers on one component (STORY-022)

| Item | File | Role |
|------|------|------|
| `tw_order`, `tw_run_system`, `tw_run`, `TwoWriterFault` | `two_writer.blood` | A small scene: two systems write Velocity (the first and the second writer), and motion writes Position. The loop runs each by id. |
| two-writer tests | `two_writer_tests.blood` | Each fault is named at the system that wrote it, and the other writer's digest is unchanged. |
