//! Unit tests for `sensitive`.

use crate::sensitive::is_sensitive_name;

#[test]
fn every_built_in_word_marks_a_name() {
    for word in [
        "token",
        "password",
        "passwd",
        "secret",
        "key",
        "auth",
        "credential",
    ] {
        assert!(is_sensitive_name(word, &[]), "word {word}");
    }
}

#[test]
fn a_word_inside_a_longer_name_matches_and_case_is_ignored() {
    assert!(is_sensitive_name("API_Token", &[]));
    assert!(is_sensitive_name("db_credentials", &[]));
}

#[test]
fn ordinary_names_do_not_match() {
    assert!(!is_sensitive_name("count", &[]));
    assert!(!is_sensitive_name("path", &[]));
    assert!(!is_sensitive_name("message", &[]));
}

#[test]
fn extra_words_extend_the_built_in_list() {
    let extra = ["session".to_string()];
    assert!(is_sensitive_name("SessionId", &extra));
    assert!(!is_sensitive_name("SessionId", &[]));
}

#[test]
fn an_empty_extra_word_matches_nothing() {
    let extra = [String::new()];
    assert!(!is_sensitive_name("count", &extra));
}
