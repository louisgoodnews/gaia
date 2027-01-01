//! The configuration file as the operator writes it. Every field is optional, so a file sets only
//! the options it names. Unknown fields are rejected, so a misspelt name is not silently ignored.

use gaia_logging::{FileConfig, Format, LogConfig};
use serde::Deserialize;

/// The fields a configuration file may set. A field the file leaves out keeps the value below it.
#[derive(Clone, Debug, Default, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct FileLayer {
    /// The level for events no directive matches, such as `info`.
    pub(crate) level: Option<String>,
    /// Scope directives, such as `info,my_crate=debug`.
    pub(crate) directives: Option<String>,
    /// The format of every sink.
    pub(crate) format: Option<Format>,
    /// Whether events go to the console.
    pub(crate) console: Option<bool>,
    /// The file sink. When given, all of its fields are required.
    pub(crate) file: Option<FileConfig>,
    /// Field names whose values are hidden in every sink, in addition to the built-in names.
    pub(crate) sensitive_fields: Option<Vec<String>>,
}

impl FileLayer {
    /// Parses the text of a configuration file.
    ///
    /// # Errors
    ///
    /// Returns the JSON error when the text is not an object, has an unknown field, or has a value
    /// of the wrong type.
    pub(crate) fn parse(text: &str) -> Result<Self, serde_json::Error> {
        serde_json::from_str(text)
    }

    /// Returns `base` with each field this file sets replaced.
    #[must_use]
    pub(crate) fn apply(&self, base: LogConfig) -> LogConfig {
        let mut config = base;
        if let Some(level) = &self.level {
            config.level = level.clone();
        }
        if let Some(directives) = &self.directives {
            config.directives = directives.clone();
        }
        if let Some(format) = self.format {
            config.format = format;
        }
        if let Some(console) = self.console {
            config.console = console;
        }
        if let Some(file) = &self.file {
            config.file = Some(file.clone());
        }
        if let Some(fields) = &self.sensitive_fields {
            config.sensitive_fields = fields.clone();
        }
        config
    }
}
