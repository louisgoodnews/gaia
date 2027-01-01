# `RecentWriter`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/recent.rs:78`
- **Visibility:** `pub` (the module is private, so it is not part of the public API)

## Purpose

The writer that receives one formatted event and adds its lines to the buffer.

## Notes

The formatter writes each event in one call, so the writer splits that call at newlines. Empty
lines are skipped. When the buffer is full, the oldest line is dropped first.
