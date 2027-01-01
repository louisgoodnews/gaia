//! The control file that changes the directives of a running process. Its name and format are
//! fixed.

use std::fs;
use std::path::{Path, PathBuf};

use serde::{Deserialize, Serialize};

use crate::directive::parse_directives;
use crate::error::ControlError;
use crate::rule::Rule;

/// The file name of the control file, inside the log directory.
pub const CONTROL_FILE: &str = "log-control.json";

/// The contents of the control file: one JSON object with a `directives` string.
#[derive(Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct ControlFile {
    /// Scope directives in the form of `LogConfig::directives`, such as `info,my_crate=debug`.
    directives: String,
}

/// Returns the path of the control file inside `directory`.
#[must_use]
pub fn control_path(directory: &Path) -> PathBuf {
    directory.join(CONTROL_FILE)
}

/// Reads the rules that the text of a control file holds.
///
/// # Errors
///
/// Returns [`ControlError::Format`] when the text is not a JSON object with a `directives` string,
/// and [`ControlError::Directive`] when those directives do not parse.
pub fn parse_control(text: &str) -> Result<Vec<Rule>, ControlError> {
    let file: ControlFile =
        serde_json::from_str(text).map_err(|error| ControlError::Format(error.to_string()))?;
    Ok(parse_directives(&file.directives)?)
}

/// Writes `directives` to the control file inside `directory`, and returns the path written.
///
/// The file is written under a temporary name and then renamed over the old one, so a poll never
/// reads half of it. The directives are checked first, and nothing is written when they do not
/// parse.
///
/// # Errors
///
/// Returns [`ControlError::Directive`] when the directives do not parse, and [`ControlError::Io`]
/// when the directory does not exist or the file cannot be written.
pub fn write_control(directory: &Path, directives: &str) -> Result<PathBuf, ControlError> {
    parse_directives(directives)?;
    let text = serde_json::to_string(&ControlFile {
        directives: directives.to_string(),
    })
    .map_err(|error| ControlError::Format(error.to_string()))?;
    let path = control_path(directory);
    let temporary = directory.join(format!("{CONTROL_FILE}.tmp"));
    fs::write(&temporary, text).map_err(ControlError::Io)?;
    fs::rename(&temporary, &path).map_err(ControlError::Io)?;
    Ok(path)
}

#[cfg(test)]
mod tests;
