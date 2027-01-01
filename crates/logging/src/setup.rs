//! Installs the global subscriber described by a [`LogConfig`].

use std::io::{self, IsTerminal};

use tracing_appender::non_blocking::WorkerGuard;
use tracing_subscriber::fmt::time::SystemTime;
use tracing_subscriber::layer::{Layer, SubscriberExt};
use tracing_subscriber::util::SubscriberInitExt;
use tracing_subscriber::{Registry, fmt};

use crate::config::{Format, LogConfig};
use crate::directive::parse_directives;
use crate::error::InitError;
use crate::filter::ScopeFilter;
use crate::human::RedactingFields;
use crate::json_event::RedactingJsonEvent;
use crate::json_fields::RedactingJsonFields;
use crate::level::parse_level;
use crate::poll::{Poller, spawn};
use crate::recent::RecentLines;
use crate::reload::{Reloads, gate};
use crate::sink::open_file;

/// Keeps the file writer and the control-file poller alive. Drop it at the end of the program, so
/// pending events are flushed.
#[must_use = "dropping the guard stops file logging and flushes pending events"]
pub struct Guard {
    /// The background writer of the file sink, when a file sink is configured.
    pub worker: Option<WorkerGuard>,
    /// The last log lines, as the sinks format them. A crash report copies them.
    pub recent: RecentLines,
    /// The thread that applies the control file, when a file sink is configured.
    _poller: Option<Poller>,
}

/// Installs the global subscriber for `config`.
///
/// When a file sink is configured, a thread polls the control file in its directory, so that the
/// directives can be changed while the process runs.
///
/// # Errors
///
/// Returns [`InitError`] for an invalid level or directive, an unusable log file, or a second call
/// in the same process.
pub fn init(config: &LogConfig) -> Result<Guard, InitError> {
    let default =
        parse_level(&config.level).ok_or_else(|| InitError::Level(config.level.clone()))?;
    let filter = ScopeFilter {
        rules: parse_directives(&config.directives)?,
        default,
    };
    let mut reloads = Reloads::new(filter);
    let (writer, worker) = match &config.file {
        Some(file) => {
            let (writer, worker) = open_file(file)?;
            (Some(writer), Some(worker))
        }
        None => (None, None),
    };

    // Every sink goes through a redacting formatter, so no sink sees a sensitive value in plain form.
    // The recent-lines buffer is a sink too, so crash reports hold only redacted text.
    let names = &config.sensitive_fields;
    let recent = RecentLines::new();
    let recent_text = (config.format == Format::Human).then(|| {
        fmt::layer()
            .with_ansi(false)
            .fmt_fields(RedactingFields::new(names.clone()))
            .with_writer(recent.clone())
            .with_filter(gate(&mut reloads))
    });
    let recent_json = (config.format == Format::Json).then(|| {
        fmt::layer()
            .fmt_fields(RedactingJsonFields::new(names.clone()))
            .event_format(RedactingJsonEvent::new(SystemTime, names.clone()))
            .with_writer(recent.clone())
            .with_filter(gate(&mut reloads))
    });
    let console_text = (config.console && config.format == Format::Human).then(|| {
        fmt::layer()
            .with_ansi(io::stderr().is_terminal())
            .fmt_fields(RedactingFields::new(names.clone()))
            .with_writer(io::stderr)
            .with_filter(gate(&mut reloads))
    });
    let console_json = (config.console && config.format == Format::Json).then(|| {
        fmt::layer()
            .fmt_fields(RedactingJsonFields::new(names.clone()))
            .event_format(RedactingJsonEvent::new(SystemTime, names.clone()))
            .with_writer(io::stderr)
            .with_filter(gate(&mut reloads))
    });
    let file_text = writer
        .clone()
        .filter(|_| config.format == Format::Human)
        .map(|w| {
            fmt::layer()
                .with_ansi(false)
                .fmt_fields(RedactingFields::new(names.clone()))
                .with_writer(w)
                .with_filter(gate(&mut reloads))
        });
    let file_json = writer.filter(|_| config.format == Format::Json).map(|w| {
        fmt::layer()
            .fmt_fields(RedactingJsonFields::new(names.clone()))
            .event_format(RedactingJsonEvent::new(SystemTime, names.clone()))
            .with_writer(w)
            .with_filter(gate(&mut reloads))
    });

    Registry::default()
        .with(console_text)
        .with(console_json)
        .with(file_text)
        .with(file_json)
        .with(recent_text)
        .with(recent_json)
        .try_init()
        .map_err(|_| InitError::AlreadyInitialised)?;

    let poller = match &config.file {
        Some(file) => Some(
            spawn(&file.directory, reloads)
                .map_err(|error| InitError::File(format!("control file poller: {error}")))?,
        ),
        None => None,
    };
    Ok(Guard {
        worker,
        recent,
        _poller: poller,
    })
}
