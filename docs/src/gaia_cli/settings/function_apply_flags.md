# `apply_flags`

- **Kind:** function
- **Crate:** `gaia_cli`
- **Source:** `src/settings.rs:69`
- **Visibility:** private

## Purpose

Replaces each option the command line gave on top of a base configuration. It is the last step of
[`resolve`](function_resolve.md), so flags beat the environment and the file.

## Parameters or fields

- `base`: the configuration built from the file and the environment.
- `flags`: the logging flags. A flag that was not given leaves the base value in place.

## Returns

The base configuration with the given flags applied.
