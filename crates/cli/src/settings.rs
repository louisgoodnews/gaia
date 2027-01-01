//! Resolves the logging configuration from three sources: a JSON file, the environment and the
//! command-line flags. A later source overrides an earlier one, so a flag beats the environment,
//! which beats the file.

mod error;
mod file;

use std::path::{Path, PathBuf};

use gaia_logging::{Format, LogConfig, apply_env_value};

use crate::args::{LogArgs, LogFormat};

pub(crate) use error::SettingsError;
pub(crate) use file::FileLayer;

/// Resolves the logging configuration for one run.
///
/// The file comes from `flag_path` when given, otherwise from `env_path`. The environment's
/// directives and the flags are then applied in that order on top of the file.
///
/// # Errors
///
/// Returns [`SettingsError`] when the chosen file cannot be read or does not parse.
pub(crate) fn resolve(
    flag_path: Option<&Path>,
    env_path: Option<String>,
    env_directives: Option<String>,
    flags: &LogArgs,
) -> Result<LogConfig, SettingsError> {
    let file = match config_path(flag_path, env_path) {
        Some(path) => read_file(&path)?,
        None => FileLayer::default(),
    };
    let base = file.apply(LogConfig::default());
    let base = apply_env_value(base, env_directives);
    Ok(apply_flags(base, flags))
}

/// Picks the configuration file: the flag when it is given, else the environment value when it is
/// not empty, else none.
#[must_use]
pub(crate) fn config_path(flag_path: Option<&Path>, env_path: Option<String>) -> Option<PathBuf> {
    match (flag_path, env_path) {
        (Some(path), _) => Some(path.to_path_buf()),
        (None, Some(value)) if !value.is_empty() => Some(PathBuf::from(value)),
        (None, _) => None,
    }
}

/// Reads and parses the configuration file at `path`.
///
/// # Errors
///
/// Returns [`SettingsError::Read`] when the file cannot be read, and [`SettingsError::Parse`]
/// when its contents are not a valid configuration.
fn read_file(path: &Path) -> Result<FileLayer, SettingsError> {
    let text = std::fs::read_to_string(path).map_err(|error| SettingsError::Read {
        path: path.to_path_buf(),
        message: error.to_string(),
    })?;
    FileLayer::parse(&text).map_err(|error| SettingsError::Parse {
        path: path.to_path_buf(),
        message: error.to_string(),
    })
}

/// Returns `base` with each option the command line gave replaced.
fn apply_flags(base: LogConfig, flags: &LogArgs) -> LogConfig {
    let mut config = base;
    if let Some(level) = &flags.log_level {
        config.level = level.clone();
    }
    if let Some(directives) = &flags.log_directives {
        config.directives = directives.clone();
    }
    if let Some(format) = flags.log_format {
        config.format = format_of(format);
    }
    config
}

/// Maps the command-line format name to the logging crate's format.
fn format_of(format: LogFormat) -> Format {
    match format {
        LogFormat::Human => Format::Human,
        LogFormat::Json => Format::Json,
    }
}

#[cfg(test)]
mod tests;
