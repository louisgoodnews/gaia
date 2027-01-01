# `RecentLines`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/recent.rs:19`
- **Visibility:** `pub`

## Purpose

The last log lines, oldest first. The buffer is a sink of its own, fed with the same redacting
formatter as the console and file sinks, so it holds only the text those sinks write.

## Notes

`init` creates the buffer and returns it in `Guard::recent`. Clones share the same lines. Two
buffers compare equal only when they are the same buffer, because their contents change over time.

The panic hook reads the buffer through `HookSettings::recent` when it writes a crash report. A
poisoned lock is still read, because the lines matter most after a panic.
