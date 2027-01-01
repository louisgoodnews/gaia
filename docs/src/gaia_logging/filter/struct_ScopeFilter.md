# `ScopeFilter`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/filter.rs:12`
- **Visibility:** `pub`

## Purpose

The rules and the default level, applied to every event that a layer sees.

## Notes

Implements `tracing_subscriber::layer::Filter`. It holds data only, so each sink can have its own copy.

The filter answers per callsite: `callsite_enabled` returns `Interest::always()` or `Interest::never()` from the metadata alone, so tracing caches the decision. `max_level_hint` returns the most verbose level that a rule or the default can enable.
