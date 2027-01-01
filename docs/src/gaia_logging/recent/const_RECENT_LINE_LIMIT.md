# `RECENT_LINE_LIMIT`

- **Kind:** const
- **Crate:** `gaia_logging`
- **Source:** `src/recent.rs:11`
- **Visibility:** `pub(crate)`

## Purpose

The number of lines the recent-lines buffer keeps. When the buffer is full, the oldest line is
dropped.

## Notes

The value is 200. It bounds the size of the recent-lines section of each crash report.
