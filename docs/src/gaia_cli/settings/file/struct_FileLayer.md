# `FileLayer`

- **Kind:** struct
- **Crate:** `gaia_cli`
- **Source:** `src/settings/file.rs:10`
- **Visibility:** `pub(crate)`

## Purpose

The configuration file as the operator writes it. Every field is optional, so a file sets only the
options it names, and the rest keep the value below them.

## Parameters or fields

- `level`: the level for unmatched events, such as `info`.
- `directives`: scope directives, such as `info,my_crate=debug`.
- `format`: `human` or `json`.
- `console`: whether events go to the console.
- `file`: the file sink. When given, `directory`, `prefix`, `rotation` and `keep` are all required.

## Notes

The file is JSON. Unknown fields are rejected, so a misspelt name is an error and not silently
ignored. A complete `LogConfig` serialised to JSON is also a valid file.
