# DEC-013: Phase-delimited causal event streams

- **Status:** accepted
- **Date:** 2027-01-01
- **Decided by:** COORD
- **Research:** [REPORT-004](../vision/REPORT-004-causal-event-streams.md) (evaluating `louisgoodnews/Dispatcher` against Blood 0.0.24 ownership, `gaia.region` budgets, and deterministic replay), `MS-009`
- **Items affected:** MS-009, EPIC-027, EPIC-028, EPIC-029, STORY-031, STORY-032, STORY-033, TASK-042 through TASK-048
- **ADR:** [ADR 0011](../adr/0011-causal-event-streams.md)

## Question

How should Gaia pass simulation events between systems, track causal outcomes in `gaia.ledger`, and draw the boundary with dynamic platform/edge dispatch?

## Options

1. **Dynamic callback pub/sub in the simulation core.** Keep string-keyed events, runtime subscription mutation, synchronous listener callbacks, and wall-clock notification durations. Fails `@budget(max_heap_allocs: 0)`, conflicts with `gaia.store` phase freezing and Blood `live_view` rules, hides data dependencies from `tools/manifest`, and makes hashes depend on registration order.
2. **Phase-delimited, declared-access `EventStream<T>` unified with `gaia.ledger` causal facts, keeping dynamic dispatch at cold edges.** Store typed plain-data structs in pre-allocated `gaia.region` buffers. Each stream is either `Frame` (reset at frame end, capacity kept) or `Persistent` (kept across frames until reset or rotated), and is bounded: `OverflowPolicy.Error` fails with a typed overflow, and `OverflowPolicy.RingDrop` overwrites the oldest slot. Gate writes and reads via `gaia.themis` capability tokens and `tools/manifest`. Tie-break events by (`namespace_id`, `system_id`, `sequence`), prefixing `frame` so the canonical key is `(frame, namespace_id, system_id, sequence)`. Link deterministic `fact_id` and `causal_parent` into `CausalLedger` (with `cost_ns` strictly non-hashed), and keep dynamic `subscribe`/`dispatch` at `gaia.theia`, `.gpak` hot-reload, and `gaia.protocol`.

## Decision

Option 2. Simulation event passing uses phase-delimited, manifest-declared `EventStream<T>` buffers of typed plain-data payloads, with an explicit `Frame` or `Persistent` lifetime and bounded capacity (`OverflowPolicy.Error` or `OverflowPolicy.RingDrop`), unified with `gaia.ledger` causal lineage. The tie-break is (`namespace_id`, `system_id`, `sequence`). Cold edges (`gaia.theia`, `.gpak` hot-reload, `gaia.protocol`) keep classic dynamic `subscribe`/`dispatch`.

## Rationale

`REPORT-004` shows that `Dispatcher`'s core strengths — typed immutable events, namespace scoping, explicit priority order, typed error variants, and structured dispatch notifications — map cleanly onto Blood structs, `gaia.themis` capabilities, and `gaia.ledger` records once callbacks, dynamic dictionaries, wall-clock timestamps, and registration-order tie-breaking are removed. Pre-allocating `EventStream<T>` in `gaia.region` preserves zero-allocation simulation loops, total canonical sorting eliminates schedule-permutation drift, and unifying `CausalFact` + `DispatchSummary` inside `gaia.ledger` lets agents query `Input -> System -> Fact -> StateHash` over `gaia.protocol` without running a separate event bus.

## Consequences

- `docs/engine/CONTRACT.md`, `docs/engine/SYSTEM-MANIFEST.md`, and `docs/engine/FRAME-LEDGER.md` are updated to specify `EventStream<T>`, manifest enforcement, causal ledger records, and the cold-edge boundary rule.
- `crates/region`, `crates/themis`, `tools/manifest`, `crates/ledger`, `crates/protocol`, and `crates/scene` implement `TASK-043` through `TASK-048` under `MS-009`.
- `gaia.ledger` `FORMAT_VERSION == 3` (`FrameFact` / `SystemFact` / `Record`), `gaia.theia` hotplug, `.gpak` hot-reload, and `gaia.protocol` edge dispatch remain intact.
