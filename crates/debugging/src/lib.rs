//! A debugging toolkit for finding and explaining faults.
//!
//! It writes crash reports for panics, checks invariants in debug builds, times named operations,
//! exposes snapshots of component state, and runs health checks. Nothing here changes program
//! behaviour while it is switched off.

#![forbid(unsafe_code)]

mod config;
mod crash;
mod health;
mod hook;
mod invariant;
mod redact;
mod registry;
mod timing;

pub use crash::{CrashReport, file_name, list, render, write};
pub use health::{Check, CheckOutcome, all_passed, run_checks};
pub use hook::{HookSettings, install, report_of};
#[doc(hidden)]
pub use invariant::__invariants_enabled;
pub use registry::{Provider, Registry, Snapshot, register, snapshot_all};
pub use timing::{format_timing, time_it};
