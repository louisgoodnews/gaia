//! The `app` command group: operating the application itself.

use serde_json::json;

use crate::format::Outcome;

/// The greeting the application prints.
pub const GREETING: &str = "Hello, world!";

/// Returns the greeting, for callers that print it themselves.
#[must_use]
pub fn greeting() -> &'static str {
    GREETING
}

/// Runs `app greet`.
#[must_use]
pub fn greet() -> Outcome {
    Outcome::new(GREETING, json!({ "greeting": GREETING }))
}

#[cfg(test)]
mod tests;
