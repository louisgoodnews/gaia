# `install`

- **Kind:** function
- **Crate:** `gaia_debugging`
- **Source:** `src/hook.rs:28`
- **Visibility:** `pub`

## Purpose

Installs the panic hook.

## Notes

After this call, a panic writes a crash report, logs an error through the logging crate, and then runs the previous hook. The panic still unwinds as it would have without the hook.
