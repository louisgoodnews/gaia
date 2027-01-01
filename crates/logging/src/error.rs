//! Error types of the logging crate.

use std::fmt;

/// A level directive that could not be parsed.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum DirectiveError {
    /// A directive with an empty target, such as `=debug` or `file:=debug`.
    EmptyTarget,
    /// A level name that is not one of the six known levels.
    UnknownLevel(String),
}

impl fmt::Display for DirectiveError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::EmptyTarget => write!(f, "directive has an empty target"),
            Self::UnknownLevel(text) => write!(f, "unknown level `{text}`"),
        }
    }
}

impl std::error::Error for DirectiveError {}

/// A failure to start logging.
#[derive(Debug)]
pub enum InitError {
    /// The scope directives were invalid.
    Directive(DirectiveError),
    /// The default level was not a known level name.
    Level(String),
    /// The log file could not be opened, or the configuration for it is invalid.
    File(String),
    /// A global subscriber is already installed in this process.
    AlreadyInitialised,
}

impl fmt::Display for InitError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Directive(error) => write!(f, "invalid directive: {error}"),
            Self::Level(text) => write!(f, "unknown default level `{text}`"),
            Self::File(reason) => write!(f, "log file: {reason}"),
            Self::AlreadyInitialised => write!(f, "logging is already initialised"),
        }
    }
}

impl std::error::Error for InitError {}

impl From<DirectiveError> for InitError {
    fn from(error: DirectiveError) -> Self {
        Self::Directive(error)
    }
}

/// A failure to read or write the control file that changes directives at runtime.
#[derive(Debug)]
pub enum ControlError {
    /// The file is not a JSON object with a `directives` string, or it could not be encoded.
    Format(String),
    /// The directives in the file do not parse.
    Directive(DirectiveError),
    /// The file could not be read or written.
    Io(std::io::Error),
}

impl fmt::Display for ControlError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Format(reason) => write!(f, "control file: {reason}"),
            Self::Directive(error) => write!(f, "invalid directive: {error}"),
            Self::Io(error) => write!(f, "control file: {error}"),
        }
    }
}

impl std::error::Error for ControlError {}

impl From<DirectiveError> for ControlError {
    fn from(error: DirectiveError) -> Self {
        Self::Directive(error)
    }
}

#[cfg(test)]
mod tests;
