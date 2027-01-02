# gaia.phoebe

The fixed-step loop: the replay context of [vision 6.1](../../docs/vision/VISION.md#61-declared-access-systems-with-swappable-contexts).
It advances a world one constant step at a time, records the inputs of each step, and hashes the world after each step
with BLAKE3-256 from `gaia.core`. All state is Q32.32 raw `i64`; no floating-point value is used.

| Item | File | Role |
|------|------|------|
| `World` | `world.blood` | Step count, positions and velocities; `World.from_parts` checks the limits that keep a step from overflowing. |
| `Input`, `InputLog` | `input.blood` | One kick to one entity; the inputs of every step, in order. |
| `step`, `step_into`, `run`, `replay` | `loop.blood` | One step over an order of system ids (`step_into` takes a caller-owned hash buffer). The loop opens and closes each system's digest around its call, and refuses a step while digests are untaken or a system closed its own. A whole log, returning the recorded log and a `Trace`; replaying a log from the same start. |
| `Trace`, `first_divergence` | `trace.blood` | The hash after each step; the first step at which two runs differ. |
| `hash_world_into`, `hash_buffer_capacity`, `Hash` | `hash.blood` | The hash of a world after a step, written into a reused buffer (no allocation per call). |
| `integrate` | `systems.blood` | A sample system the tests run. |
| `World.position_at`, `velocity_at`, `set_position`, `set_velocity` | `world.blood` | Read and write one entity by index, for systems in other packages (`gaia.scene`). |

A system is any function of type `(mut World, Vec<Input>) -> ()`; the loop calls it once per step. A run that names a
missing entity, or kicks past `KICK_LIMIT_RAW`, fails at that step before any system runs.

The public setters refuse both an invalid entity index and a value outside the respective position or velocity bound;
a refused write leaves the world unchanged. TASK-023's synthetic past-bound fault uses a separate explicitly authorised FaultInjection
fixture seam, accepting only a positive excess of at most one fixed-point unit; it is not an ordinary component write.
