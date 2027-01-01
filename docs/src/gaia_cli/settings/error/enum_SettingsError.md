# `SettingsError`

- **Kind:** enum
- **Crate:** `gaia_cli`
- **Source:** `src/settings/error.rs:8`
- **Visibility:** `pub(crate)`

## Purpose

Why a configuration file could not be used. The message is shown to the operator as
`error: cannot read config file <path>: ...` or `error: invalid config file <path>: ...`.

## Variants

- `Read { path, message }`: the file could not be read, for example because it does not exist.
- `Parse { path, message }`: the file is not a valid configuration. The message names the field or
  the position.
