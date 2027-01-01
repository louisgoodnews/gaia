# `set`

- **Kind:** function
- **Crate:** `gaia_cli`
- **Source:** `src/commands/log.rs:38`
- **Visibility:** `pub`

## Purpose

Runs `log set <directives>`. It writes the control file that the running process polls, so its log levels change without a restart.

## Parameters or fields

- `text`: the directives, such as `info,my_crate::parser=debug`.
- `context`: the configuration, whose file sink gives the log directory.

## Returns

An outcome whose text names the file written.

## Errors

Returns an error with `runtime log changes are not available` when no file sink is configured, and an error when the directives do not parse or the file cannot be written.

## Notes

The running process must use the same log directory, so the same configuration file or environment. See `function_write_control` in `docs/src/gaia_logging/control/`.
