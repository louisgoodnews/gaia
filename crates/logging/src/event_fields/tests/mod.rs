//! Unit tests for `event_fields`.

use crate::event_fields::EventFields;

#[test]
fn an_event_without_fields_is_an_empty_object() {
    assert_eq!(EventFields::new().finish().unwrap(), "{}");
}
