# `tail`

- **Kind:** function
- **Crate:** `gaia_cli`
- **Source:** `src/commands/log.rs:36`
- **Visibility:** `pub`

## Purpose

Runs `log tail <file>`: prints the last lines of a log file. The file is read backwards in chunks, so memory does not grow with the file size. Invalid UTF-8 is replaced rather than failing the command.

## Parameters or fields

- `path`: the file to read.
- `count`: how many lines to print.

## Errors

`CommandError` when the file cannot be opened or read.
