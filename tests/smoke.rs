//! Integration tests exercise the crate's public API from the outside.

use gaia::greeting;

#[test]
fn greeting_matches_expected_text() {
    assert_eq!(greeting(), "Hello, world!");
}
