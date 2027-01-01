# `CHUNK_SIZE`

- **Kind:** const
- **Crate:** `gaia_cli`
- **Source:** `src/commands/log/reverse.rs:6`
- **Visibility:** `pub(super)`

## Purpose

How many bytes are read from a file at a time while scanning it backwards for line ends.

## Notes

Memory used by `log tail` is about this size plus the lines being returned. The value is 8 KiB.
