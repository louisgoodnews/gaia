# `LogArgs`

- **Kind:** struct
- **Crate:** `gaia_cli`
- **Source:** `src/args.rs:34`
- **Visibility:** `pub`

## Purpose

The logging options the command line sets. Each one overrides the configuration file and the
environment, and a value that is not given keeps the value below it.

## Parameters or fields

- `log_level`: the level for events no directive matches, given as `--log-level <LEVEL>`.
- `log_directives`: scope directives, given as `--log-directives <DIRECTIVES>`.
- `log_format`: the format of every sink, `human` or `json`, given as `--log-format <FORMAT>`.

## Notes

All three flags are global, so they may follow the command. Precedence is applied by
[`resolve`](settings/function_resolve.md).
