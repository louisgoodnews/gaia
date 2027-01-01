# `init`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/setup.rs:30`
- **Visibility:** `pub`

## Purpose

Installs the global subscriber for a configuration.

## Parameters or fields

- `config`: the logging configuration.

## Returns

A guard that must be kept alive. It holds the recent-lines buffer, which records every event that
passes the scope rules, whether or not the console or file sink is on.

## Errors

`InitError` for an invalid level or directive, an unusable log file, or a second call in the same process.
