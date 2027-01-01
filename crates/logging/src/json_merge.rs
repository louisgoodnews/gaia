//! Merges two JSON objects written by the stock JSON visitor, for fields recorded on a span later.

use std::collections::BTreeMap;
use std::fmt;

/// Returns one compact JSON object with the members of `current` and `added`. A key in `added`
/// replaces the same key in `current`, and the keys come out sorted, as the stock formatter writes
/// them.
///
/// Keys are compared as written, so escaped keys may order differently from the decoded order.
///
/// # Errors
///
/// Returns `fmt::Error` when either input is not a compact JSON object of the stock form.
pub(crate) fn merge_objects(current: &str, added: &str) -> Result<String, fmt::Error> {
    let mut members = BTreeMap::new();
    for (key, value) in split_members(current)? {
        members.insert(key, value);
    }
    for (key, value) in split_members(added)? {
        members.insert(key, value);
    }
    let body: Vec<String> = members
        .iter()
        .map(|(key, value)| format!("\"{key}\":{value}"))
        .collect();
    Ok(format!("{{{}}}", body.join(",")))
}

/// Splits a compact JSON object into its members, as pairs of raw key text and raw value text.
fn split_members(object: &str) -> Result<Vec<(&str, &str)>, fmt::Error> {
    let inner = object
        .strip_prefix('{')
        .and_then(|rest| rest.strip_suffix('}'))
        .ok_or(fmt::Error)?;
    if inner.is_empty() {
        return Ok(Vec::new());
    }
    split_top_level(inner).into_iter().map(member).collect()
}

/// Splits `text` at each comma that is outside a string and outside any nested object or array.
fn split_top_level(text: &str) -> Vec<&str> {
    let mut parts = Vec::new();
    let (mut depth, mut in_string, mut escaped, mut start) = (0_usize, false, false, 0);
    for (index, byte) in text.bytes().enumerate() {
        if in_string {
            if escaped {
                escaped = false;
            } else if byte == b'\\' {
                escaped = true;
            } else if byte == b'"' {
                in_string = false;
            }
            continue;
        }
        match byte {
            b'"' => in_string = true,
            b'{' | b'[' => depth += 1,
            b'}' | b']' => depth = depth.saturating_sub(1),
            b',' if depth == 0 => {
                parts.push(&text[start..index]);
                start = index + 1;
            }
            _ => {}
        }
    }
    parts.push(&text[start..]);
    parts
}

/// Splits one member, `"key":value`, into the raw key text without quotes and the raw value text.
fn member(part: &str) -> Result<(&str, &str), fmt::Error> {
    let after_open = part.strip_prefix('"').ok_or(fmt::Error)?;
    let close = closing_quote(after_open).ok_or(fmt::Error)?;
    let key = &after_open[..close];
    let value = after_open[close + 1..]
        .strip_prefix(':')
        .ok_or(fmt::Error)?;
    Ok((key, value))
}

/// Returns the byte index of the first quote in `text` that is not escaped by a backslash.
fn closing_quote(text: &str) -> Option<usize> {
    let mut escaped = false;
    for (index, byte) in text.bytes().enumerate() {
        match (escaped, byte) {
            (true, _) => escaped = false,
            (false, b'\\') => escaped = true,
            (false, b'"') => return Some(index),
            _ => {}
        }
    }
    None
}

#[cfg(test)]
mod tests;
