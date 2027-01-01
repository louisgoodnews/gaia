# Engine collections: iteration order

This note records the iteration order of engine collections. It implements CONTRACT section 9.2 (Hash-table iteration
order MUST NOT affect simulation output) and vision section 6.12. It does not change the contract. A different order
needs an ADR that supersedes this note.

## The order

Every engine collection that is iterated during simulation MUST iterate in ascending order of a stable key. The key is
a number the content defines: an entity index, or an explicit key the caller supplies. Iteration order MUST NOT depend
on:

- memory addresses or allocation order,
- hash-table seeds or bucket layout,
- thread scheduling, completion order or the number of workers,
- the order in which items were inserted.

Where work is split across workers, the results are merged in ascending chunk index order, whatever order the chunks
ran in (see "Parallel work" below).

## Why ascending key order

- **Defined by contents.** Two runs with the same contents visit entries in the same order, so the result does not
  depend on history or on the machine.
- **Cheap to state and check.** The order is a comparison on one integer. A reviewer can see it, and a test can
  check it.
- **Matches the hashing rule.** A hash over the entries in their iteration order is then a function of the contents
  alone (vision 6.3 needs this for per-step hashes).

Hash maps and insertion order are rejected. `std.Map` keeps insertion order until a removal, and `std.OrderedMap`
keeps order on removal; both depend on the order of calls, so neither meets this rule on its own.

## The ordered map

`crates/core/ordered_map.blood` (package `gaia.core`) holds the map. It maps a `u64` key to an `i64` value and keeps
its entries in a vector sorted by key, with no duplicate keys.

- `lookup` is a binary search, O(log n).
- `insert` and `remove` shift the tail, O(n). Fine for the sizes the engine uses now; a tree can replace it behind the
  same operations if measurement asks for one (CONTRACT 12.3 needs a measurement first).
- `entry_at(m, i)` walks the map in key order, for `i` from zero up to `len`.

The map lives in `gaia.core` rather than a package of its own. CONTRACT 11.1 names packages after Titans, and no
Titan in the vision's module map fits an ordered collection. Moving it needs an ADR that either extends the naming rule
or assigns a Titan; until then it stays in `gaia.core`.

## Hashing

`crates/core/ordered_hash.blood` hashes a sequence of entries with BLAKE3-256 from `gaia.core`. Each entry is written
as eight little-endian bytes of key, then eight little-endian bytes of value, in the order given. A value is an `i64`,
written as its two's complement bit pattern, so negative values are fixed width. No length prefix is needed because
every entry is 16 bytes. The encoding is fixed width, as the determinism model requires before checksumming.

## Parallel work

`crates/core/ordered_chunks.blood` holds the rule for splitting work, and is the check for it:

1. A fixed list of items is split into `n` contiguous chunks.
2. Each chunk is run into its own map. The chunks run in the order `run_order(n)` returns, which here is not index
   order.
3. The per-chunk maps are merged in ascending chunk index order, with `merge_in_index_order`.
4. The merged map is hashed.

The merged hash must be the same for every `n`. `ordered_chunks_tests.blood` checks this for `n` = 1 to 4. The
control `unmerged_hash` concatenates the chunks in run order with no merge. It changes with `n`, which shows the check
can fail.

## What is not covered

- The two-machine check (vision 6.12 success test: the M1 scene on two machines with different core counts) is not
  done. It needs two machines. The chunk test shows the merge rule is independent of worker count on one machine.
- The chunk test runs sequentially. It does not use Blood's `std.tasks` workers, so it does not test thread
  scheduling directly. The run order is recorded and varied, which is the property being checked.
