# `gate`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/reload.rs:50`
- **Visibility:** `pub`

## Purpose

Returns a reloadable filter for one sink, and keeps its reload handle in `Reloads`.

## Parameters or fields

- `reloads`: the reload handles of every sink. The new handle is added to it.

## Returns

The `reload::Layer` that the sink's subscriber wraps around its filter. Its rules start from the initial filter in `Reloads`.

## Notes

This was a method on `Reloads` until it broke principle 4, which forbids `&mut self` methods in an inherent `impl` block. The call sites are `gate(&mut reloads)`. A later `Reloads::apply` changes this sink too, because the handle is kept.
