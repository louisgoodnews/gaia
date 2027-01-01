//! Timing of named operations.

use std::time::{Duration, Instant};

use gaia_logging::{debug, debug_span};

/// Runs `operation` inside a debug span named after it, logs how long it took inside that span,
/// and returns its result.
///
/// Every event raised by `operation` carries the span's `operation` field, and so does the timing
/// event. The span is not recorded when the scope rules exclude `debug` for the calling code.
pub fn time_it<T>(name: &str, operation: impl FnOnce() -> T) -> T {
    let span = debug_span!("timing", operation = name);
    let _entered = span.enter();
    let start = Instant::now();
    let result = operation();
    let elapsed = start.elapsed();
    debug!("{}", format_timing(name, elapsed));
    result
}

/// Formats a duration for people, in milliseconds with three decimals: `name took 1.500 ms`.
#[must_use]
pub fn format_timing(name: &str, elapsed: Duration) -> String {
    format!("{name} took {:.3} ms", elapsed.as_secs_f64() * 1000.0)
}

#[cfg(test)]
mod tests;
