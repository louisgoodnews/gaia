# Vision Report 004: Causal Event Streams — Evolving `Dispatcher` for Gaia

Status: **Proposed research report.** Extends [VISION.md](VISION.md) sections 6.1, 6.9, 6.10, and 6.12, and evaluates the author's Python prototype [louisgoodnews/Dispatcher](https://github.com/louisgoodnews/Dispatcher) against Gaia's Blood architecture. Commits Gaia to no API or schedule; any adoption requires a measured prototype and ADR before modifying [docs/engine/CONTRACT.md](../engine/CONTRACT.md).

## 1. Why this report exists

A classic design question when building a game engine is whether to place an **event subscription/dispatching system** at the core alongside an ECS — or to replace dynamic pub/sub with a more deterministic, data-oriented primitive.

This report evaluates the specific architecture of [louisgoodnews/Dispatcher](https://github.com/louisgoodnews/Dispatcher) (reviewed from its `README.md`, `src/dispatcher/main.py`, `src/dispatcher/core/exceptions.py`, and `docs/` specifications) against Gaia's constraints, and proposes **Causal Event Streams**: a synthesis that keeps `Dispatcher`'s strongest ideas while eliminating its Python-era friction with Blood, determinism, and agentic control.

## 2. Evaluation of `louisgoodnews/Dispatcher`

### What maps directly onto Gaia

| `Dispatcher` concept | Gaia counterpart | Why it fits |
|---|---|---|
| Immutable `DispatcherEvent` (`id`, `name`, `code`, `data`) | Plain-data structs in `gaia.region` / `gaia.ledger` | Matches data-first, hashable, replayable state. |
| Read-only `DispatcherEventNotification` (`start`, `end`, `duration`, `status`, `content`, `errors`) | `gaia.ledger.FrameFact` / `SystemFact` | Every dispatch produces an observable, structured outcome record — the exact intuition behind Gaia's frame ledger. |
| Namespace scoping (`namespace="global"`, etc.) | `gaia.themis` capability scopes / `gaia.protocol` command groups | Clean isolation boundary for subsystems and agent permissions. |
| Priority ordering | `gaia.phoebe` explicit frame order (`order: Vec<u16>`) | Superior to arbitrary hash-table iteration once tie-breaking is total. |
| Typed error hierarchy (`DispatcherDispatchingError`, `DispatcherSubscriptionLookupError`, …) | Blood `fails { ... }` typed enums | Maps cleanly to exhaustive `match` handling. |
| `persistent` subscription toggle | Static vs. frame-region lifetimes (`gaia.store` / `gaia.region`) | Aligns with Gaia's lifetime-partitioned storage. |

### Where `Dispatcher` clashes with Gaia's simulation core

1. **String-keyed routing and `dict[str, Any]` payloads.** Dynamic dicts lose compile-time typing, introduce hash-table iteration hazards (`VISION.md` §6.12), allocate on the heap (violating `@budget(max_heap_allocs: 0)`), and hide data dependencies from `gaia.themis` and `tools/manifest`.
2. **Synchronous callback invocation inside `dispatch()`.** Calling `function(event)` directly violates phase freezing (`gaia.store`): closures capturing mutable world references fight Blood's ownership model (no lifetime syntax), and re-entrant `dispatch()` chains obscure which system caused a state change.
3. **Wall-clock `datetime` timestamps in notifications.** `start`/`end` wall-clock timestamps cannot enter deterministic simulation hashes (`VISION.md` §6.3, §6.11). In Gaia, `frame: u64` + deterministic sequence index define identity, while `cost_ns` lives strictly in the non-hashed telemetry side of `gaia.ledger`.
4. **Equal-priority tie-breaking and runtime subscription mutation.** Equal priorities fall back to registration order; mutating `_subscriptions` at runtime weakens static manifest verification.
5. **OOP boilerplate.** `Factory`/`Builder` classes and a monolithic 116 KB `core.py` conflict with [docs/rules/blood.md](../rules/blood.md) (150-line file limit, structs-and-functions over classes).

## 3. Proposal A: Phase-Delimited, Declared-Access Event Streams

**Novelty:** *Known pattern (double-buffered ECS events, as in Bevy), tightened with Gaia's Blood manifests and zero-alloc regions.*

Keep the ergonomic mental model of `Dispatcher`, but replace runtime callbacks with **typed, append-only buffers in `gaia.region`**:

- **Producers** declare `writes: [EventStream<T>]` in their `gaia.themis` manifest; `emit(stream, event)` appends a plain-data struct to the frame arena (zero closures, zero heap allocations, no re-entrancy).
- **Consumers** declare `reads: [EventStream<T>]` and run in a later phase over a **frozen, read-only slice** of the stream (enforced by Blood's ownership checker).
- **Ordering** is determined by the topological manifest order plus a total tie-breaker (namespace ID, system ID, sequence index) — never runtime registration history.
- **Persistence** is explicit: a stream resets at frame end (`gaia.region`) unless declared `persistent` in static/dynamic storage.

## 4. Proposal B: Unifying Event Dispatch with `gaia.ledger` (Causal Fact Stream)

**Novelty:** *Proposed combination.* Unifies `DispatcherEventNotification`, pub/sub event streams, and `gaia.ledger` into a **single append-only, hash-chained causal log per frame**.

### Core idea

Instead of running a separate event bus *alongside* the frame ledger:

1. Every emitted event is a **typed fact** carrying a deterministic `fact_id: u64` and an optional `causal_parent: u64` (linking, for example, `InputReceived → KickApplied → VelocityChanged → ImpactAudio`).
2. When a phase executes, the ledger records the dispatch outcome as a **Notification-style summary** (inspired directly by `DispatcherEventNotification`): event count, consuming systems, typed error variants (if any), and non-hashed `cost_ns` against declared budget.
3. **Simulation hashing** hashes the ordered causal facts (excluding `cost_ns` and any wall-clock data), making every event stream automatically replayable and bisectable.
4. **Agent introspection (`gaia.protocol`):** An AI agent can trace *"why did this entity stop moving at frame 42?"* with one causal-lineage query instead of inspecting callback stacks.

## 5. Proposal C: Incremental Reactive Rules (Beyond Pub/Sub and Polling)

**Novelty:** *Recombination (Datalog / DECS-style rules over ECS chunks + causal facts).*

Once events are plain-data facts in a phase-delimited stream, gameplay reactions no longer need imperative callbacks *or* repetitive polling loops:

- Reactions are declared as pure rules over component tables and event streams (e.g., *"for every `(A, B)` pair with `Colliding` and `Fragile`, emit `Fracture(parent = collision.fact_id)`"*).
- Evaluated incrementally only over **dirty chunks** (reusing `VISION.md` §6.3's dirty tracking).
- Connects directly to `VISION.md` §6.5 (interaction rules by type pair), [REPORT-001](REPORT-001-reversible-exact-simulation.md) (reversibility), and [REPORT-003](REPORT-003-causal-mesh-wave-acoustics.md) (declarative gameplay invariants).

## 6. Where classic `Dispatcher` semantics still belong

Dynamic `subscribe` / `dispatch` remains the right tool at Gaia's **cold, non-simulation edges**:

- `gaia.theia` platform events (window resize, focus, evdev/gamepad hotplug).
- `.gpak` asset hot-reload hash-swap notifications.
- `gaia.protocol` command routing (`crates/protocol/dispatch.blood` already follows the `Envelope → Response | Refusal` pattern).
- Optional debug/telemetry hooks in `gaia.metis`.

## 7. Success test

- Implement a minimal `EventStream<T>` backed by `gaia.region` with two producers and two consumers in `gaia.scene`, tagged with `causal_parent` IDs recorded in `gaia.ledger`.
- **Pass criteria:**
  1. Emitting or reading an undeclared event stream fails manifest/check verification.
  2. Zero heap allocations occur across 1 000 frames (`@budget(max_heap_allocs: 0)`).
  3. Permuting registration order yields byte-identical per-frame ledger hashes.
  4. Given a seeded collision fault, a query over the causal fact stream reconstructs the exact chain `Input → System → Fact → StateHash` in one lookup.

## 8. Research basis

- Author's prototype evaluated here: [louisgoodnews/Dispatcher](https://github.com/louisgoodnews/Dispatcher) (`README.md`, `src/dispatcher/main.py`, `src/dispatcher/core/exceptions.py`, and `docs/DISPATCHER_*.md`).
- Phase-delimited double-buffered events in ECS: [Bevy Events / docs.rs](https://docs.rs/bevy/latest/bevy/prelude/trait.System.html).
- Scheduling-independent ECS programs: [arXiv:2508.15264](https://arxiv.org/abs/2508.15264).
- Declarative ECS (DECS) semantics: [SBC OpenLib](https://sol.sbc.org.br).
- Cross-references: [REPORT-001](REPORT-001-reversible-exact-simulation.md), [REPORT-003](REPORT-003-causal-mesh-wave-acoustics.md).
