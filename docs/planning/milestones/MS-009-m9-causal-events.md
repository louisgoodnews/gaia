---
id: MS-009
type: milestone
title: "M9: Causal event streams"
status: done
target_date: null
references: [docs/vision/VISION.md, docs/vision/REPORT-004-causal-event-streams.md, docs/engine/CONTRACT.md, docs/engine/FRAME-LEDGER.md, docs/engine/SYSTEM-MANIFEST.md]
created: 2027-01-01
updated: 2027-01-02
---

# MS-009: M9: Causal event streams

Epics join this milestone by setting `milestone: MS-009` in their own frontmatter.

## Goal

Replace ad-hoc runtime event callbacks in simulation with phase-delimited, declared-access `EventStream<T>` buffers backed by `gaia.region` and unified with `gaia.ledger` as a causal fact stream, preserving `Dispatcher`'s immutable events, namespaces, priority order, and outcome notifications while keeping classic dynamic dispatch strictly at cold platform/edge boundaries.

## Exit criteria

- [x] Systems declare `reads` and `writes` on typed `EventStream<T>` buffers in `gaia.themis` manifests, and undeclared access is rejected by the checker. (`EPIC-027`, `STORY-031`, `TASK-044`)
- [x] Zero heap allocations occur across 1 000 frames of event emission and consumption (`@budget(max_heap_allocs: 0)`). (`EPIC-029`, `STORY-033`, `TASK-048`)
- [x] Permuting registration order produces byte-identical per-frame hashes in `gaia.ledger`. (`EPIC-029`, `STORY-033`, `TASK-048`)
- [x] Every emitted fact records a deterministic `fact_id` and optional `causal_parent`, and an agent can query the full causal lineage over `gaia.protocol`. (`EPIC-028`, `STORY-032`, `TASK-045`, `TASK-046`)
- [x] A dirty-chunk reactive rule prototype demonstrates declarative reaction without imperative callbacks or re-entrant dispatch. (`EPIC-029`, `STORY-033`, `TASK-047`)

## Out of scope

- Replacing `gaia.theia` platform hotplug, `.gpak` hot-reload, or `gaia.protocol` edge routing with simulation event streams.
- Wall-clock `datetime` timestamps inside simulation hashes or deterministic fact identity.
- Dynamic string-keyed or `dict[str, Any]` event payloads in simulation code.

## Risks

- Event stream buffers may grow unexpectedly on high-churn scenes, so each stream needs a bounded capacity inside `gaia.region`.
- Equal-priority ordering bugs can reintroduce non-determinism if the total tie-breaker is not enforced everywhere.
- Causal-lineage metadata increases ledger record size and must stay within the frame-time and memory budget.
