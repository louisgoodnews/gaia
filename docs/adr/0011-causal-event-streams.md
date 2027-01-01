# 0011. Phase-delimited causal event streams

- **Status:** accepted. Decision record: [DEC-013](../decisions/DEC-013-causal-event-streams.md).

## Context

Gaia needs an event mechanism for simulation systems without sacrificing compile-time access checking, zero-allocation frame loops, or bit-exact deterministic replay. Research report [REPORT-004](../vision/REPORT-004-causal-event-streams.md) evaluated classic dynamic `subscribe`/`dispatch` against Gaia's constraints and identified four incompatibilities in simulation code:

1. **Dynamic string-keyed maps and payloads.** Heap-allocated dictionaries (`dict[str, Any]`) bypass static typing, hide dependencies from `gaia.themis` and `tools/manifest`, violate `@budget(max_heap_allocs: 0)`, and introduce hash-table iteration hazards.
2. **Synchronous re-entrant callbacks.** Invoking listener closures inside `dispatch()` conflicts with phase freezing and Blood's ownership/view rules, and obscures which system caused a downstream state change.
3. **Wall-clock timestamps in event records.** Recording `datetime` or monotonic clock values inside simulation identity or ledger hashes breaks cross-machine determinism.
4. **Registration-order tie-breaking.** Falling back to runtime subscription order when priorities match causes schedule-dependent state and ledger hashes.

At the same time, dynamic event routing remains appropriate at cold, non-simulation boundaries (`gaia.theia` platform hotplug, `.gpak` hot-reload notifications, and `gaia.protocol` command dispatch).

## Decision

1. **Typed, plain-data `EventStream<T>` buffers in `gaia.region`.**
   - Simulation events are statically typed `@derive(Copy, Eq)` plain-data structs (`T: Discard`) stored in `EventEnvelope<T>` inside pre-allocated `EventStream<T>` buffers backed by `gaia.region`.
   - Floating-point fields (`f32`/`f64`), string-keyed maps, dynamic objects, and closures are prohibited in simulation event payloads.
2. **Phase-delimited capability gating in `gaia.themis`.**
   - Producers hold `EventCtx<R, StreamWrites<E>>` and append via `EventCtx.emit` during write phases (zero closures, zero heap allocations, no re-entrant dispatch).
   - At the write-to-read phase transition, the scheduler/caller runs `gaia.region.canonicalize` in-place.
   - Consumers hold `EventCtx<StreamReads<E>, W>` and obtain a read-only `FrozenStream<E>` (`view EventStream<E>`) via `EventCtx.freeze`, preventing concurrent mutation via Blood's `live_view` rules.
   - System manifests under `tools/manifest/` declare `reads`, `writes`, `observed_reads`, `observed_writes`, `priority`, `namespace_id`, and `system_id`, and reject undeclared stream access, malformed stream declarations, invalid priority metadata, and ambiguous equal-priority ties.
3. **Explicit stream lifetimes (`StreamLifetime`).**
   - `Frame`: resets in O(1) at frame end (`end_frame` -> `reset`), incrementing `generation` and clearing entries while retaining pre-allocated capacity.
   - `Persistent`: survives across frame boundaries until explicitly reset or rotated, bounded by `capacity`.
4. **Bounded capacity (`OverflowPolicy`).**
   - `OverflowPolicy.Error` (default for simulation streams): exceeding `capacity` (including `capacity == 0`) fails deterministically with `StreamError.Overflow { stream_id, capacity }` without allocating.
   - `OverflowPolicy.RingDrop`: maintains a bounded ring buffer over `capacity` pre-allocated slots; `capacity == 0` fails with `StreamError.Overflow`, while `capacity > 0` overwrites the oldest slot at `head`, advances `head = (head + 1) % capacity`, and increments `dropped` with zero heap allocations.
5. **Total deterministic tie-breaking order.**
   - The tie-break is (`namespace_id`, `system_id`, `sequence`) ascending. `sequence` is that producer system's per-frame monotonic counter (`0, 1, 2, ...`). Registration order is not a key.
   - `frame` is not a tie-break field. It is the chronological prefix: `sequence` restarts each frame, so a `Persistent` stream would not stay in frame order without it. `canonicalize` therefore sorts in-place by `(frame, namespace_id, system_id, sequence)` ascending. Frozen slices and ledger hashes do not depend on registration order.
6. **Collision-free deterministic `fact_id`, optional `causal_parent`, and ledger unification.**
   - Every emitted event receives a deterministic non-zero `fact_id: u64` computed at `emit` time via a pure full-width SplitMix64 cascade over `(frame, stream_id, namespace_id, system_id, sequence)`, plus an optional `causal_parent: Option<u64>`.
   - `gaia.ledger` extends alongside `FORMAT_VERSION == 3` with `CausalFact`, `DispatchSummary` (outcome counts, sorted consumers, typed `DispatchOutcome`), and `CausalLedger` (`CAUSAL_FORMAT_VERSION = 1`).
   - Performance telemetry (`cost_ns: u32`, `budget_ns: u32`) and wall-clock timestamps MUST NOT enter `fact_id`, `CausalFact` hashes, or `CausalLedger` record hashes; `cost_ns` lives strictly in the non-hashed telemetry fields of `DispatchSummary`.
   - `gaia.protocol` exposes `query_lineage` so agents can reconstruct `Input -> System -> Fact -> StateHash` chains from a `fact_id` or diverging `frame`.
7. **Cold-edge boundary rule.**
   - Classic dynamic `subscribe`/`dispatch` stays at cold, non-simulation boundaries and MUST NOT be replaced by simulation `EventStream<T>`: `gaia.theia` platform hotplug (window resize, focus, evdev/gamepad hotplug), `.gpak` asset hot-reload notifications, `gaia.protocol` edge command routing (`Envelope -> Response | Refusal`), and optional debug/telemetry hooks in `gaia.metis`.
8. **Declarative reactive rules.**
   - Pure reactive rules evaluate over dirty chunks and frozen `EventStream<T>` slices, emitting downstream facts with `causal_parent = Some(trigger.fact_id)` without callbacks or re-entrant dispatch.

## Consequences

Easier: compile-time and manifest-level rejection of undeclared event dependencies; `@budget(max_heap_allocs: 0)` across steady-state event loops; byte-identical per-frame ledger hashes across registration-order permutations; single-query causal fault localisation by AI agents; and incremental dirty-chunk reactive gameplay rules.

Harder: every simulation event type must be a bounded plain-data `@derive(Copy, Eq)` struct sized upfront in `gaia.region`, and every producer/consumer system must maintain explicit manifest access declarations and deterministic `(priority, namespace_id, system_id)` metadata.
