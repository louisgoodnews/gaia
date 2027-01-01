# `read_file`

- **Kind:** function
- **Crate:** `gaia_cli`
- **Source:** `src/settings.rs:57`
- **Visibility:** private

## Purpose

Reads the configuration file at a path and parses it into a `FileLayer`.

## Parameters or fields

- `path`: the file to read. A path given explicitly that does not exist is an error, not a silent
  default.

## Returns

The parsed `FileLayer`.

## Errors

- `SettingsError::Read` when the file cannot be read.
- `SettingsError::Parse` when its text is not a valid configuration, including unknown fields.
