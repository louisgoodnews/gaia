//! The error that the configuration sources report when a file cannot be used.

use std::fmt;
use std::path::PathBuf;

/// Why a configuration file could not be used.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) enum SettingsError {
    /// The file could not be read, for example because it does not exist.
    Read {
        /// The file that was read.
        path: PathBuf,
        /// What the operating system reported.
        message: String,
    },
    /// The file is not a valid configuration. The message names the field or the position.
    Parse {
        /// The file that was parsed.
        path: PathBuf,
        /// What the parser reported.
        message: String,
    },
}

impl fmt::Display for SettingsError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Read { path, message } => {
                write!(f, "cannot read config file {}: {message}", path.display())
            }
            Self::Parse { path, message } => {
                write!(f, "invalid config file {}: {message}", path.display())
            }
        }
    }
}

impl std::error::Error for SettingsError {}
