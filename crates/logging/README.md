# gaia-logging

Structured logging to the console and to rolling files, configurable per source file, module, crate
and application. It is built on `tracing`, and it redacts sensitive field values before they reach a
sink. See
[docs/src/](../../docs/src/) for the reference of each item.
