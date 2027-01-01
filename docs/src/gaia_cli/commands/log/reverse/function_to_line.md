# `to_line`

- **Kind:** function
- **Crate:** `gaia_cli`
- **Source:** `src/commands/log/reverse.rs:80`
- **Visibility:** private

## Purpose

Turns the bytes of one line into text. It removes a trailing `\r`, so CRLF files read the same as LF files, and replaces invalid UTF-8 with U+FFFD so that one bad byte does not fail the command.
