# `Replace`

- **Kind:** type
- **Crate:** `gaia_logging`
- **Source:** `src/reload.rs:11`
- **Visibility:** private

## Purpose

A function that replaces the filter of one sink through its reload handle.

## Returns

`Ok(())`, or the `reload::Error` when the subscriber that holds the sink is gone.

## Notes

One is kept for each gate. Stored in `Reloads`, see `struct_Reloads`.
