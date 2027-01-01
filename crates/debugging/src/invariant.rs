//! Invariant checks. The `invariant!` macro is exported from the crate root.

/// Whether invariant checks are active.
///
/// This is evaluated when this crate is compiled, so the `invariants` feature of this crate
/// (not of the crate calling `invariant!`) decides the outcome. Debug builds always check.
#[doc(hidden)]
pub const fn __invariants_enabled() -> bool {
    cfg!(any(debug_assertions, feature = "invariants"))
}

/// Panics with `name` when `condition` is false.
///
/// The check runs in debug builds, and in release builds when this crate's `invariants` feature
/// is on. Otherwise the condition is not evaluated at runtime, so it must be free of side effects.
///
/// ```
/// gaia_debugging::invariant!(1 + 1 == 2, "arithmetic holds");
/// ```
#[macro_export]
macro_rules! invariant {
    ($condition:expr, $name:literal $(,)?) => {
        if $crate::__invariants_enabled() && !($condition) {
            panic!("invariant violated: {}", $name);
        }
    };
}

#[cfg(test)]
mod tests;
