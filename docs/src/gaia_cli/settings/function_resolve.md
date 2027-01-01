# `resolve`

- **Kind:** function
- **Crate:** `gaia_cli`
- **Source:** `src/settings.rs:25`
- **Visibility:** `pub(crate)`

## Purpose

Builds the logging configuration for one run from three sources. A later source overrides an
earlier one: the file sets the base, the environment's directives override it, and the flags
override both.

## Parameters or fields

- `flag_path`: the file given on the command line, if any.
- `env_path`: the value of `AGENTIC_STARTER_CONFIG`, if set.
- `env_directives`: the value of `AGENTIC_LOG`, if set.
- `flags`: the logging flags the command line gave.

## Returns

The effective `LogConfig`. With no file and no options, it equals `LogConfig::default()`.

## Errors

Returns `SettingsError::Read` when the chosen file cannot be read, and `SettingsError::Parse` when
it is not a valid configuration.

## Example

```rust
// Illustrative only: the binary calls this with the parsed command line.
let config = resolve(None, None, None, &LogArgs::default())?;
```

## Notes

The file
is chosen by [`config_path`](function_config_path.md) and read by `read_file`.
