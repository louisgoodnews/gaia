# `LogFormat`

- **Kind:** enum
- **Crate:** `gaia_cli`
- **Source:** `src/args.rs:50`
- **Visibility:** `pub`

## Purpose

The log output formats the command line accepts, as `--log-format human` or `--log-format json`.

## Variants

- `Human`: one line per event, for people.
- `Json`: one JSON object per line, for machines.

## Notes

Converted to the logging crate's `Format` by `format_of` in the settings module. An unknown name is a
usage error, reported by the parser.
