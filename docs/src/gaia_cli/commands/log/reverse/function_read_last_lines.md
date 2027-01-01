# `read_last_lines`

- **Kind:** function
- **Crate:** `gaia_cli`
- **Source:** `src/commands/log/reverse.rs:19`
- **Visibility:** `pub(super)`

## Purpose

Returns the last `count` lines of a seekable source, or all of them when there are fewer. The source is read backwards in chunks of `CHUNK_SIZE` bytes and the scan stops once `count` lines are found, so memory depends on `count` and the longest line, not on the source size.

## Parameters or fields

- `source`: anything that can be read and seeked, such as a file.
- `count`: how many lines to return. Zero returns no lines.

## Returns

The lines in their original order. A final newline ends the last line and does not add an empty one. A `\r` before each newline is removed. Bytes that are not valid UTF-8 become U+FFFD.

## Errors

`io::Error` when the source cannot be positioned or read.
