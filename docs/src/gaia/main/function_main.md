# `main`

- **Kind:** function
- **Crate:** `gaia`
- **Source:** `src/main.rs:1`
- **Visibility:** private (binary entry point)

## Purpose

Entry point of the binary. Prints the library's greeting to standard output and exits.
It holds no logic of its own, so it stays a thin wrapper around the library.

## Parameters or fields

None. Command-line arguments are not read yet.

## Returns

Nothing. The process exits with status `0` when `main` returns.

## Errors

If writing to standard output fails, `println!` panics. Handle that here once the binary
needs to report errors instead of panicking.

## Example

```sh
cargo run
# Hello, world!
```

## Notes

- Calls [`greeting`](../../lib/function_greeting.md).
