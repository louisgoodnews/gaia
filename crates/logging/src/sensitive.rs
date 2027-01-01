//! The field names that mark a recorded value as secret, and the test that matches a name to them.

/// Words that make a field name sensitive when they appear anywhere in it.
const SENSITIVE_WORDS: [&str; 7] = [
    "token",
    "password",
    "passwd",
    "secret",
    "key",
    "auth",
    "credential",
];

/// Returns true when a field `name` is sensitive, so that its value must be hidden.
///
/// The name is sensitive when it contains one of the built-in words, or one of the `extra` words
/// from `LogConfig::sensitive_fields`. The match is a substring match that ignores ASCII case, so
/// `api_key` and `keyboard` both match `key`. An empty
/// extra word is ignored, because it would match every name.
#[must_use]
pub fn is_sensitive_name(name: &str, extra: &[String]) -> bool {
    let lowered = name.to_ascii_lowercase();
    SENSITIVE_WORDS.iter().any(|word| lowered.contains(word))
        || extra
            .iter()
            .filter(|word| !word.is_empty())
            .any(|word| lowered.contains(&word.to_ascii_lowercase()))
}

#[cfg(test)]
mod tests;
