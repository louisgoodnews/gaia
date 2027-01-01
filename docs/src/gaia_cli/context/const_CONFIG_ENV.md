# `CONFIG_ENV`

- **Kind:** const
- **Crate:** `gaia_cli`
- **Source:** `src/context.rs:14`
- **Visibility:** `pub`

## Purpose

The name of the environment variable that holds the path of the logging configuration file, for
example `AGENTIC_STARTER_CONFIG=/etc/app/log.json`.

## Notes

The `--config` flag takes precedence over this variable. An empty value counts as unset.
