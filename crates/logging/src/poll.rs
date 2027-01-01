//! The thread that reads the control file of a running process and applies its directives.

use std::fs;
use std::io;
use std::path::Path;
use std::sync::mpsc::{self, RecvTimeoutError, Sender};
use std::thread;
use std::time::Duration;

use tracing::{error, info};

use crate::control::{control_path, parse_control};
use crate::reload::Reloads;

/// How often the control file is read. A change takes effect within this time.
pub const POLL_INTERVAL: Duration = Duration::from_secs(1);

/// What the poller last saw, so that an unchanged file is neither applied nor reported again.
#[derive(Debug, Default)]
pub struct Watch {
    /// The text of the file at its last read, or `None` before any read that found it.
    seen: Option<String>,
    /// Whether the last read failed for a reason other than a missing file.
    failing: bool,
}

impl Watch {
    /// Returns the state at start-up, where the file's current text is the baseline. A file that
    /// is already there is therefore not applied; only a later change is.
    #[must_use]
    pub fn baseline(path: &Path) -> Self {
        // A read that fails here leaves no baseline, so the first poll reads the file again and
        // reports the failure, instead of the failure being dropped here.
        Self {
            seen: fs::read_to_string(path).ok(),
            failing: false,
        }
    }
}

/// Keeps the polling thread running. Dropping it stops the thread after its current poll.
#[derive(Debug)]
pub struct Poller {
    /// Its drop closes the channel that the thread waits on between polls.
    _stop: Sender<()>,
}

/// Starts a thread that polls the control file inside `directory` until the returned [`Poller`]
/// is dropped.
///
/// # Errors
///
/// Returns the I/O error when the thread cannot be started.
pub fn spawn(directory: &Path, reloads: Reloads) -> io::Result<Poller> {
    let path = control_path(directory);
    let mut watch = Watch::baseline(&path);
    let (stop, stopped) = mpsc::channel::<()>();
    thread::Builder::new()
        .name("log-control".to_string())
        .spawn(move || {
            loop {
                poll_once(&path, &reloads, &mut watch);
                match stopped.recv_timeout(POLL_INTERVAL) {
                    Err(RecvTimeoutError::Timeout) => {}
                    Ok(()) | Err(RecvTimeoutError::Disconnected) => break,
                }
            }
        })?;
    Ok(Poller { _stop: stop })
}

/// Reads the control file once, and applies it when its text changed since the last read.
///
/// A missing file is not an error. A file that does not parse is logged and ignored, so the
/// directives applied before stay in force. A read that fails for another reason is logged once,
/// until a later read succeeds.
pub fn poll_once(path: &Path, reloads: &Reloads, watch: &mut Watch) {
    let text = match fs::read_to_string(path) {
        Ok(text) => text,
        Err(problem) if problem.kind() == io::ErrorKind::NotFound => return,
        Err(problem) => {
            if !watch.failing {
                error!("cannot read log control file {}: {problem}", path.display());
            }
            watch.failing = true;
            return;
        }
    };
    watch.failing = false;
    if watch.seen.as_deref() == Some(text.as_str()) {
        return;
    }
    match parse_control(&text) {
        Ok(rules) => match reloads.apply(rules) {
            Ok(()) => info!("log directives changed by {}", path.display()),
            Err(problem) => error!("cannot apply log directives: {problem}"),
        },
        Err(problem) => error!("ignoring log control file {}: {problem}", path.display()),
    }
    watch.seen = Some(text);
}

#[cfg(test)]
mod tests;
