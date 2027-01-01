# System manifests

Every engine system has a manifest: a small text file that states what the system reads and writes,
its frame-time budget, and its determinism class. CI checks the manifests with the `manifests` step of
the local gate (`scripts/ci/ci.py`), which runs the checker in `tools/manifest/`. This page is the format
and the rules it enforces. It implements vision section 6.10 and contract section 9, rule 1.

## Where a manifest lives

A manifest is a file named `<system>.manifest`, kept in the folder of the package that holds the system.
The gate searches `crates/` and `app/` at any depth. A manifest that is not under those folders is not
checked.

## Format

One `key: value` pair per line. A line that starts with `#` is a comment, and a blank line is ignored.
The keys are mostly fixed: seven required keys define every system manifest, and four optional keys support
`EventStream<T>` read auditing and deterministic equal-priority scheduling. A key the format does not define, or a key
written twice, refuses the whole file.

| Key | Value | Meaning |
|---|---|---|
| `system` | a name | The system's name, as it appears in reports. Required. |
| `owns` | comma-separated components or `EventStream<T>` | The components and event streams this system owns. Each item has exactly one owner. Required; may be empty. |
| `reads` | comma-separated components or `EventStream<T>` | The components and event streams the system reads. Required; may be empty. |
| `writes` | comma-separated components or `EventStream<T>` | The components and event streams the system is allowed to write. Required; may be empty. |
| `observed_writes` | comma-separated components or `EventStream<T>` | The components and event streams the system's code writes, recorded by the system's author. Required; may be empty. |
| `observed_reads` | comma-separated components or `EventStream<T>` | Optional. The components and event streams the system's code reads. |
| `priority` | non-negative whole number (`>= 0`) | Optional. Schedule priority for phase ordering. |
| `namespace_id` | non-negative whole number (`>= 0`) | Optional. Namespace identifier used to tie-break equal `priority` systems. |
| `system_id` | non-negative whole number (`>= 0`) | Optional. System identifier used to tie-break equal `(priority, namespace_id)` systems. |
| `budget_us` | a whole number | The frame-time budget in microseconds. Must be greater than zero. |
| `determinism` | `strict`, `ordered` or `external` | The determinism class (see below). |

Example:

```text
# Integrates velocity into position.
system: integrate
owns: Position
reads: Velocity, Position
writes: Position
observed_writes: Position
budget_us: 150
determinism: strict
```

## Event stream declarations and tie-breaking (ADR 0011)

Typed simulation event streams are declared as `EventStream<TypeName>` inside `owns`, `reads`, `writes`,
`observed_writes`, and `observed_reads`, where `TypeName` is a non-empty plain-data `@derive(Copy, Eq)` struct name with
no spaces or nested angle brackets.

- **Ownership:** Every valid `EventStream<T>` in `reads` or `writes` must have exactly one manifest listing it in `owns`.
  The same rule is specified for `observed_reads` and `observed_writes`, and the checker does not scan those lists.
- **Phase-delimited capability checks:** The specification pairs manifest declarations with `EventCtx<R, W>`
  (`StreamReads<E>` / `StreamWrites<E>`) in `gaia.themis`. `tools/manifest` verifies that every valid `EventStream<T>` in
  `observed_reads` is listed in `reads` and every valid `EventStream<T>` in `observed_writes` is listed in `writes`.
  The stream buffer is `gaia.region` (TASK-043). The manifest checker enforces rules 8 to 12 (TASK-044). `EventCtx` stays
  specified in ADR 0011 and is not in the tree: this task does not add a `gaia.themis` type. It does not change
  `gaia.ledger` or `query_lineage`.
- **Deterministic tie-breaking:** When two or more manifests declare the same `priority`, every equal-priority manifest
  must provide `namespace_id` and `system_id`, and no two systems may share the same `(priority, namespace_id, system_id)`
  tuple. That tuple orders systems. It is not the event tie-break. Within a stream the tie-break is
  (`namespace_id`, `system_id`, `sequence`) ascending, never registration order. `sequence` restarts each frame, so the
  canonical key prefixes `frame`: `(frame, namespace_id, system_id, sequence)`.
- **Lifetimes and capacity are not manifest keys.** The stream still has one explicit lifetime and a bounded capacity,
  as ADR 0011 defines them. `Frame` resets in O(1) at frame end and keeps its capacity. `Persistent` keeps entries
  across frames until reset or rotated, and stays within `capacity`. `OverflowPolicy.Error` (the simulation default)
  fails with a typed overflow and does not allocate, including when `capacity == 0`. `OverflowPolicy.RingDrop`
  overwrites the oldest slot when `capacity > 0`, and still overflows when `capacity == 0`.
- **Cold edges are not streams.** Classic dynamic `subscribe`/`dispatch` stays at `gaia.theia`, `.gpak` hot-reload, and
  `gaia.protocol` (optional `gaia.metis` debug hooks included). A manifest MUST NOT declare those edges as
  `EventStream<T>`.

Example with event streams and tie-breakers:

```text
# Evaluates reactive fracture rules over dirty chunks.
system: reactive_fracture
owns: EventStream<FractureFact>
reads: EventStream<CollisionFact>
writes: EventStream<FractureFact>
observed_reads: EventStream<CollisionFact>
observed_writes: EventStream<FractureFact>
priority: 20
namespace_id: 1
system_id: 11
budget_us: 80
determinism: strict
```

## Determinism classes

- `strict`: the output does not depend on the order systems run in or the order entities are visited.
- `ordered`: the output depends only on the declared iteration order, never on the schedule.
- `external`: the output depends on a host service, such as the clock or input. Such a system cannot be
  replayed from its inputs alone.

## Rules the checker enforces

The checker reports each violation with its file, its rule name and a detail. The rule names are:

1. `malformed`: the file has a line with no colon, an unknown key, or a repeated key. Its other checks are skipped.
2. `missing-field`: a required key is absent.
3. `bad-budget`: `budget_us` is not a positive whole number.
4. `unknown-determinism`: `determinism` is not one of the three classes.
5. `undeclared-write`: `observed_writes` names a component that `writes` does not list. A token that begins with
   `EventStream` is not this rule. A valid stream uses rule 9, and a malformed one uses rule 10.
6. `no-owner`: `reads` or `writes` names a valid component or a valid `EventStream<T>` that no manifest owns.
   Names in `observed_reads` and `observed_writes` are not scanned for `no-owner`; that clause stays specified but
   unchecked. A malformed `EventStream` token is rule 10, not rule 6.
7. `duplicate-owner`: two `owns` entries list the same component or the same valid `EventStream<T>`.
8. `undeclared-stream-read`: `observed_reads` names a valid `EventStream<T>` that `reads` does not list.
9. `undeclared-stream-write`: `observed_writes` names a valid `EventStream<T>` that `writes` does not list (reported instead of `undeclared-write`).
10. `malformed-stream`: a token beginning with `EventStream` does not match `EventStream<NonEmptyInner>` (missing `<`/`>`, empty inner name, spaces, or nested `<>`). Cascading `no-owner` and `undeclared-stream-*` violations are suppressed on that malformed token.
11. `bad-priority`: `priority`, `namespace_id`, or `system_id` is present but is not a non-negative integer (`>= 0`). Zero is allowed. A manifest that breaks this rule is left out of rule 12.
12. `ambiguous-priority`: two or more manifests share a valid `priority` and either lack `namespace_id` or `system_id`, or collide on `(priority, namespace_id, system_id)`. An entry that omits a tie-break is reported when any other valid entry shares its priority. A full collision is reported once, on the later manifest in scan order, so a colliding pair is one violation. A priority that no other manifest shares needs no tie-break.

A system with an empty `observed_writes` and an empty `writes` is valid: it writes nothing.

## Running it

```text
blood run tools/manifest                  # the gate's run: crates/ and app/
blood run tools/manifest -- <folder>...   # any folders, for example a fixture set
```

The checker prints one line per violation and a count of files read. It exits with status 1 when there
is any violation, and the gate then fails. The same `manifests` step runs this checker, so rules 8 to 12
fail that step. The fixtures under `tools/manifest/fixtures/` are tested by `blood test tools/manifest`,
separately from the gate. `clean/` must raise no violation. `violations/` must raise exactly five: one
each of `missing-field`, `bad-budget`, `unknown-determinism`, `undeclared-write`, and `no-owner`.
`events_clean/` must raise no violation. `events_violations/` must raise exactly five: one
`undeclared-stream-read`, one `undeclared-stream-write`, one `malformed-stream`, one `bad-priority`, and
one `ambiguous-priority`. That set must not also raise `undeclared-write` or `no-owner`.
