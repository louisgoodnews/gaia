# `poll_once`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/poll.rs:63`
- **Visibility:** `pub`

## Purpose

Reads the control file once, and applies it when its text changed since the last read.

## Parameters or fields

- `path`: the control file.
- `reloads`: the gates to change.
- `watch`: what was seen before, updated by this call.

## Errors

Nothing is returned. A missing file is not an error. A file that does not parse is logged at error level and ignored, and the last good directives stay in force. A read that fails for another reason is logged once, until a read succeeds.

## Notes

Each poll is a function of the file and `watch`, so the poller thread stays a thin loop around it.
