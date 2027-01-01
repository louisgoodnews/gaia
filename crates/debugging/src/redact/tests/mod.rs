//! Unit tests for `redact`.

use gaia_logging::PLACEHOLDER;

use crate::redact::redact_arguments;

/// Turns string slices into the owned argument list the function takes.
fn args(items: &[&str]) -> Vec<String> {
    items.iter().map(|item| item.to_string()).collect()
}

#[test]
fn space_form_redacts_the_next_argument() {
    let redacted = redact_arguments(&args(&["app", "--token", "abc123", "run"]));
    assert_eq!(redacted, args(&["app", "--token", PLACEHOLDER, "run"]));
}

#[test]
fn equals_form_redacts_the_text_after_the_equals_sign() {
    let redacted = redact_arguments(&args(&["--password=hunter2", "run"]));
    assert_eq!(redacted, args(&["--password=<redacted>", "run"]));
}

#[test]
fn equals_form_keeps_later_equals_signs_inside_the_value() {
    let redacted = redact_arguments(&args(&["--secret=a=b"]));
    assert_eq!(redacted, args(&["--secret=<redacted>"]));
}

#[test]
fn every_sensitive_word_marks_a_flag() {
    for word in [
        "token",
        "password",
        "passwd",
        "secret",
        "key",
        "auth",
        "credential",
    ] {
        let flag = format!("--my-{word}");
        let redacted = redact_arguments(&args(&[flag.as_str(), "value"]));
        assert_eq!(redacted, args(&[flag.as_str(), PLACEHOLDER]), "word {word}");
    }
}

#[test]
fn matching_ignores_case_and_leading_dashes() {
    let redacted = redact_arguments(&args(&["-API-Key", "x", "--Passwd=y"]));
    assert_eq!(
        redacted,
        args(&["-API-Key", PLACEHOLDER, "--Passwd=<redacted>"])
    );
}

#[test]
fn a_word_inside_a_longer_name_matches() {
    let redacted = redact_arguments(&args(&["--credentials", "file"]));
    assert_eq!(redacted, args(&["--credentials", PLACEHOLDER]));
}

#[test]
fn non_sensitive_flags_are_untouched() {
    let input = args(&["--verbose", "--output", "file.txt", "--count=3"]);
    assert_eq!(redact_arguments(&input), input);
}

#[test]
fn the_short_flag_p_is_redacted_by_exact_match() {
    let redacted = redact_arguments(&args(&["-p", "secret", "-p=hunter2", "-pw", "x"]));
    assert_eq!(
        redacted,
        args(&["-p", PLACEHOLDER, "-p=<redacted>", "-pw", "x"])
    );
}

#[test]
fn positional_arguments_are_untouched() {
    let input = args(&["secret-file.txt", "token", "password=x"]);
    assert_eq!(redact_arguments(&input), input);
}

#[test]
fn a_sensitive_flag_at_the_end_does_not_panic() {
    let input = args(&["app", "--token"]);
    assert_eq!(redact_arguments(&input), input);
}

#[test]
fn an_empty_list_stays_empty() {
    assert!(redact_arguments(&[]).is_empty());
}
