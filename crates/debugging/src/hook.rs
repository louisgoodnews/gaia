//! The panic hook: writes a crash report, logs the panic, then runs the hook installed before it.

use std::panic::PanicHookInfo;
use std::path::PathBuf;
use std::time::{SystemTime, UNIX_EPOCH};

use gaia_logging::{LogConfig, RecentLines, error};

use crate::config::render_config;
use crate::crash::{CrashReport, write};
use crate::redact::redact_arguments;

/// What the panic hook needs to know about the application.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct HookSettings {
    /// Directory that receives crash reports.
    pub report_dir: PathBuf,
    /// Application version, copied into each report.
    pub version: String,
    /// Command-line arguments. Each report stores them with secret values redacted.
    pub arguments: Vec<String>,
    /// Logging configuration. Each report records it in full, so it must hold no secret values.
    pub config: LogConfig,
    /// The recent log lines. Each report copies them, so they must hold only redacted text. The
    /// handle comes from the logging guard; a new, empty buffer records nothing.
    pub recent: RecentLines,
}

/// Installs the panic hook.
///
/// After this call, every panic writes a crash report to `settings.report_dir`, logs an error
/// through the logging crate, and then runs the hook that was installed before. The panic still
/// unwinds as it would have without the hook.
pub fn install(settings: HookSettings) {
    let previous = std::panic::take_hook();
    std::panic::set_hook(Box::new(move |info| {
        let report = report_of(info, &settings);
        match write(&settings.report_dir, &report, std::process::id()) {
            Ok(path) => error!(report = %path.display(), "panic: {}", report.message),
            Err(problem) => {
                error!(%problem, "panic, and its report could not be written: {}", report.message)
            }
        }
        previous(info);
    }));
}

/// Builds the crash report for one panic from the hook's information.
#[must_use]
pub fn report_of(info: &PanicHookInfo<'_>, settings: &HookSettings) -> CrashReport {
    let payload = info.payload();
    let message = payload
        .downcast_ref::<&str>()
        .map(|text| text.to_string())
        .or_else(|| payload.downcast_ref::<String>().cloned())
        .unwrap_or_else(|| "panic with a non-text payload".to_string());
    let location = info.location().map_or_else(
        || "unknown location".to_string(),
        |place| format!("{}:{}:{}", place.file(), place.line(), place.column()),
    );
    CrashReport {
        version: settings.version.clone(),
        unix_seconds: SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map_or(0, |elapsed| elapsed.as_secs()),
        arguments: report_arguments(settings),
        message,
        location,
        configuration: render_config(&settings.config),
        recent_lines: settings.recent.snapshot(),
        backtrace: std::backtrace::Backtrace::force_capture().to_string(),
    }
}

/// The arguments a crash report records: the process arguments with secret values redacted.
pub(crate) fn report_arguments(settings: &HookSettings) -> Vec<String> {
    redact_arguments(&settings.arguments)
}

#[cfg(test)]
mod tests;
