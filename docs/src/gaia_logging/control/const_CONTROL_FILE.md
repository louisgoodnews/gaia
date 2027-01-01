# `CONTROL_FILE`

- **Kind:** const
- **Crate:** `gaia_logging`
- **Source:** `src/control.rs:14`
- **Visibility:** `pub`

## Purpose

The file name of the control file that changes directives at runtime. The cli writes it and the running process polls it.

## Notes

Its name is fixed. Changing the name is a new decision. Related: `function_write_control` and `function_parse_control` in `control`, and `function_poll_once` in `poll`.
