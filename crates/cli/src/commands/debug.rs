//! The `debug` command group: state snapshots, health checks and crash reports.

use std::path::Path;

use gaia_debugging::{CheckOutcome, Snapshot, all_passed, list, run_checks, snapshot_all};
use serde_json::json;

use crate::context::Context;
use crate::error::CommandError;
use crate::format::Outcome;

/// Runs `debug dump`: prints every registered snapshot.
///
/// # Errors
///
/// Returns [`CommandError`] when the snapshots cannot be serialised.
pub fn dump(context: &Context) -> Result<Outcome, CommandError> {
    let snapshots = snapshot_all(&context.registry);
    let text = snapshots
        .iter()
        .map(describe_snapshot)
        .collect::<Vec<_>>()
        .join("\n");
    let data =
        serde_json::to_value(&snapshots).map_err(|error| CommandError::new(error.to_string()))?;
    Ok(Outcome::new(text, data))
}

/// Runs `debug check`: runs every health check. Fails when one of them fails.
///
/// # Errors
///
/// Returns [`CommandError`] listing the failed checks, when at least one failed.
pub fn check(context: &Context) -> Result<Outcome, CommandError> {
    let outcomes = run_checks(&context.checks);
    let text = outcomes
        .iter()
        .map(describe_check)
        .collect::<Vec<_>>()
        .join("\n");
    if all_passed(&outcomes) {
        let data = serde_json::to_value(&outcomes)
            .map_err(|error| CommandError::new(error.to_string()))?;
        return Ok(Outcome::new(text, data));
    }
    let failed = outcomes.iter().filter(|outcome| !outcome.passed).count();
    Err(CommandError::new(format!(
        "{text}\n{failed} check(s) failed"
    )))
}

/// Runs `debug crashes <dir>`: lists the crash reports, oldest first.
///
/// # Errors
///
/// Returns [`CommandError`] when the directory exists but cannot be read.
pub fn crashes(dir: &Path) -> Result<Outcome, CommandError> {
    let paths =
        list(dir).map_err(|error| CommandError::new(format!("{}: {error}", dir.display())))?;
    let names: Vec<String> = paths
        .iter()
        .map(|path| path.display().to_string())
        .collect();
    Ok(Outcome::new(names.join("\n"), json!(names)))
}

/// Describes one snapshot in one line: `cli: version=0.1.0`.
fn describe_snapshot(snapshot: &Snapshot) -> String {
    let fields = snapshot
        .fields
        .iter()
        .map(|(key, value)| format!("{key}={value}"))
        .collect::<Vec<_>>()
        .join(" ");
    format!("{}: {fields}", snapshot.name)
}

/// Describes one check result in one line: `PASS name` or `FAIL name: reason`.
fn describe_check(outcome: &CheckOutcome) -> String {
    match (&outcome.passed, &outcome.reason) {
        (true, _) => format!("PASS {}", outcome.name),
        (false, Some(reason)) => format!("FAIL {}: {reason}", outcome.name),
        (false, None) => format!("FAIL {}", outcome.name),
    }
}

#[cfg(test)]
mod tests;
