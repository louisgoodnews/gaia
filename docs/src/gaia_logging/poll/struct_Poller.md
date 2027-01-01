# `Poller`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/poll.rs:29`
- **Visibility:** `pub`

## Purpose

Keeps the polling thread running. Dropping it stops the thread after its current poll.

## Parameters or fields

- Its only field is a channel sender whose drop ends the thread.

## Notes

Held by `Guard`, so the thread runs as long as logging does.
