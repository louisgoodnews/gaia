# `spawn`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/poll.rs:40`
- **Visibility:** `pub`

## Purpose

Starts the thread that polls the control file in a log directory.

## Parameters or fields

- `directory`: the log directory of the file sink.
- `reloads`: the gates to change, moved into the thread.

## Returns

The `Poller` that keeps the thread running.

## Errors

Returns the I/O error when the thread cannot be started.

## Notes

Called by `init` after the subscriber is installed, only when a file sink is configured. The control file's text at this call is the baseline, so a file already present is not applied. Without a file sink there is no control file, so runtime changes are not available.
