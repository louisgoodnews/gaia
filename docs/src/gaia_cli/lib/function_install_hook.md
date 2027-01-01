# `install_hook`

- **Kind:** function
- **Crate:** `gaia_cli`
- **Source:** `src/lib.rs:110`
- **Visibility:** private

## Purpose

Installs the panic hook, so that panics leave a crash report in the crash directory.

## Parameters or fields

- `arguments`: the command-line arguments, copied into each report.
- `config`: the logging configuration, recorded in each report.
- `recent`: the recent-lines buffer of the logging guard, or an empty buffer when logging was
  already set up by someone else.
