# `Watch`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/poll.rs:20`
- **Visibility:** `pub`

## Purpose

What the poller last saw in the control file, so that an unchanged file is neither applied nor reported again.

## Parameters or fields

- `seen`: the text at its last read, or `None` before the file was found.
- `failing`: whether the last read failed for a reason other than a missing file.

## Notes

A file that does not parse is recorded in `seen`, so the error is logged once, not on every poll.
