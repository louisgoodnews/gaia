//! The recent-lines buffer: the last log lines as the sinks format them, kept for crash reports.

use std::collections::VecDeque;
use std::fmt;
use std::io;
use std::sync::{Arc, Mutex, PoisonError};

use tracing_subscriber::fmt::MakeWriter;

/// The number of lines the buffer keeps. When it is full, the oldest line is dropped.
pub(crate) const RECENT_LINE_LIMIT: usize = 200;

/// The last [`RECENT_LINE_LIMIT`] log lines, oldest first.
///
/// The buffer is a sink of its own, fed by a layer that uses the same redacting formatter as the
/// other sinks. It therefore holds only the text that the other sinks write. Clones share the
/// same lines.
#[derive(Clone)]
pub struct RecentLines {
    /// The lines, shared with every clone and with the writers that feed them.
    lines: Arc<Mutex<VecDeque<String>>>,
}

impl RecentLines {
    /// Returns an empty buffer.
    #[must_use]
    pub fn new() -> Self {
        Self {
            lines: Arc::new(Mutex::new(VecDeque::with_capacity(RECENT_LINE_LIMIT))),
        }
    }

    /// Returns a copy of the buffered lines, oldest first. The buffer itself is not changed.
    #[must_use]
    pub fn snapshot(&self) -> Vec<String> {
        // A poisoned lock is still read: a crash report needs these lines most after a panic.
        self.lines
            .lock()
            .unwrap_or_else(PoisonError::into_inner)
            .iter()
            .cloned()
            .collect()
    }
}

impl Default for RecentLines {
    fn default() -> Self {
        Self::new()
    }
}

impl PartialEq for RecentLines {
    /// Two buffers are equal when they are the same buffer, because their contents change over time.
    fn eq(&self, other: &Self) -> bool {
        Arc::ptr_eq(&self.lines, &other.lines)
    }
}

impl Eq for RecentLines {}

impl fmt::Debug for RecentLines {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.debug_struct("RecentLines").finish_non_exhaustive()
    }
}

impl<'writer> MakeWriter<'writer> for RecentLines {
    type Writer = RecentWriter;

    fn make_writer(&'writer self) -> Self::Writer {
        RecentWriter {
            lines: Arc::clone(&self.lines),
        }
    }
}

/// The writer that receives one formatted event and adds its lines to the buffer.
pub struct RecentWriter {
    /// The buffer that receives the lines.
    lines: Arc<Mutex<VecDeque<String>>>,
}

impl io::Write for RecentWriter {
    fn write(&mut self, buf: &[u8]) -> io::Result<usize> {
        // The formatter writes a whole event in one call, so a line is never split across calls.
        let text = String::from_utf8_lossy(buf);
        let mut lines = self.lines.lock().unwrap_or_else(PoisonError::into_inner);
        for line in text.lines().filter(|line| !line.is_empty()) {
            if lines.len() >= RECENT_LINE_LIMIT {
                lines.pop_front();
            }
            lines.push_back(line.to_string());
        }
        Ok(buf.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

#[cfg(test)]
mod tests;
