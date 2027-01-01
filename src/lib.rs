//! The root library of the template. The command-line crate holds the logic; this crate re-exports
//! the parts that the binary and tests use.

#![forbid(unsafe_code)]

pub use gaia_cli::{greeting, run};
