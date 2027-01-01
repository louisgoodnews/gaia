//! The logging configuration as crash report text: one `name: value` line per field, in a fixed order.

use gaia_logging::LogConfig;

/// Renders `config` as `name: value` lines, one per field, in a fixed order.
///
/// No field of `LogConfig` is secret today, so each value is written as it is. A field that holds
/// a secret must be redacted here before it is rendered. A missing file sink
/// is written as `file: none`, so a report always has the same set of lines.
#[must_use]
pub(crate) fn render_config(config: &LogConfig) -> String {
    let head = format!(
        "level: {}\ndirectives: {}\nformat: {:?}\nconsole: {}\n",
        config.level, config.directives, config.format, config.console
    );
    let file = match &config.file {
        Some(file) => format!(
            "file.directory: {}\nfile.prefix: {}\nfile.rotation: {:?}\nfile.keep: {}\n",
            file.directory.display(),
            file.prefix,
            file.rotation,
            file.keep
        ),
        None => "file: none\n".to_string(),
    };
    format!("{head}{file}")
}

#[cfg(test)]
mod tests;
