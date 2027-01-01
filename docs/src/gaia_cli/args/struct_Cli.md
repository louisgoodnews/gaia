# `Cli`

- **Kind:** struct
- **Crate:** `gaia_cli`
- **Source:** `src/args.rs:12`
- **Visibility:** `pub`

## Purpose

The whole command line: the global `--format` flag, the logging configuration file and logging
flags, and the optional command.

## Parameters or fields

- `format`: how to print the result, `text` or `json`.
- `config`: the logging configuration file, given as `--config <PATH>`. It overrides the path in
  `AGENTIC_STARTER_CONFIG`.
- `log`: the logging flags, flattened into the command line (see [`LogArgs`](struct_LogArgs.md)).
- `command`: the command to run. `None` means the application greets.

## Notes

Clap derives the parser and the help from this type. The doc comment becomes the program's description.
