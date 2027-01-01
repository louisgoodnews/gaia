//! Redaction of sensitive command-line arguments, so that crash reports never store secrets.

use gaia_logging::{PLACEHOLDER, is_sensitive_name};

/// Returns true when a flag name, given without its leading dashes, contains a sensitive word.
///
/// The names are the logging crate's built-in list, so both crates agree. The comparison ignores
/// ASCII case, so `API-TOKEN` and `api_token` are both sensitive. A word inside a longer name also
/// matches, so `credentials` is sensitive through `credential`.
fn is_sensitive(name: &str) -> bool {
    is_sensitive_name(name, &[])
}

/// Returns true when a flag, as written on the command line, carries a secret value.
///
/// The short flag `-p` is sensitive by exact match only, as in `-p secret`. Other short flags
/// are matched by name, like long flags, so `-p` does not make names that merely contain `p`
/// sensitive.
fn is_sensitive_flag(head: &str) -> bool {
    head == "-p" || (head.starts_with('-') && is_sensitive(head.trim_start_matches('-')))
}

/// Returns a copy of `arguments` in which the values of sensitive flags are replaced by
/// [`PLACEHOLDER`]. The flag names stay visible, so the report still shows what was passed.
///
/// Two forms are handled. In `--name value` the next argument is the value. In `--name=value`
/// the text after the first `=` is the value. Positional arguments are copied unchanged, and a
/// sensitive flag at the end of the list has no value, so it is copied unchanged too.
#[must_use]
pub(crate) fn redact_arguments(arguments: &[String]) -> Vec<String> {
    let mut redacted = Vec::with_capacity(arguments.len());
    let mut value_follows = false;
    for argument in arguments {
        if std::mem::take(&mut value_follows) {
            redacted.push(PLACEHOLDER.to_string());
            continue;
        }
        let (head, has_value) = match argument.split_once('=') {
            Some((head, _)) => (head, true),
            None => (argument.as_str(), false),
        };
        let sensitive = is_sensitive_flag(head);
        match (sensitive, has_value) {
            (true, true) => redacted.push(format!("{head}={PLACEHOLDER}")),
            (true, false) => {
                redacted.push(argument.clone());
                value_follows = true;
            }
            (false, _) => redacted.push(argument.clone()),
        }
    }
    redacted
}

#[cfg(test)]
mod tests;
