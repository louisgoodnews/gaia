# `config_path`

- **Kind:** function
- **Crate:** `gaia_cli`
- **Source:** `src/settings.rs:43`
- **Visibility:** `pub(crate)`

## Purpose

Chooses the configuration file. The flag wins over the environment, so a one-off run can point at a
different file without changing the environment.

## Parameters or fields

- `flag_path`: the file given with `--config`, if any.
- `env_path`: the value of `AGENTIC_STARTER_CONFIG`, if set.

## Returns

The path to read, or `None` when neither source names one. An empty environment value is `None`.

## Example

```rust
// The flag wins over the environment.
assert_eq!(config_path(Some(Path::new("a.json")), Some("b.json".into())), Some("a.json".into()));
```
