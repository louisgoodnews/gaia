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
The keys are fixed. A key the format does not define, or a key written twice, refuses the whole file.

| Key | Value | Meaning |
|---|---|---|
| `system` | a name | The system's name, as it appears in reports. Required. |
| `owns` | comma-separated components | The components this system owns. Each component has exactly one owner. Required; may be empty. |
| `reads` | comma-separated components | The components the system reads. Required; may be empty. |
| `writes` | comma-separated components | The components the system is allowed to write. Required; may be empty. |
| `observed_writes` | comma-separated components | The components the system's code writes, recorded by the system's author. Required; may be empty. |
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
5. `undeclared-write`: `observed_writes` names a component that `writes` does not list.
6. `no-owner`: `reads` or `writes` names a component that no manifest owns.
7. `duplicate-owner`: two manifests both list the same component in `owns`.

A system with an empty `observed_writes` and an empty `writes` is valid: it writes nothing.

## Running it

```text
blood run tools/manifest                  # the gate's run: crates/ and app/
blood run tools/manifest -- <folder>...   # any folders, for example a fixture set
```

The checker prints one line per violation and a count of files read. It exits with status 1 when there
is any violation, and the gate then fails. The fixtures under `tools/manifest/fixtures/` are tested by
`blood test tools/manifest`, separately from the gate: `clean/` must raise no violation, and
`violations/` must raise exactly five, one of each rule above except `malformed` and `duplicate-owner`.
