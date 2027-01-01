# `read_range`

- **Kind:** function
- **Crate:** `gaia_cli`
- **Source:** `src/commands/log/reverse.rs:72`
- **Visibility:** private

## Purpose

Reads the bytes from `start` up to, but not including, `end`.

## Parameters or fields

- `source`: the source to read.
- `start`, `end`: the byte range. Callers keep it to at most `CHUNK_SIZE` bytes.

## Errors

`io::Error` when the source cannot be positioned or the range cannot be read in full.
