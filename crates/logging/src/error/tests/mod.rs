//! Unit tests for `error`.

use crate::error::{ControlError, DirectiveError, InitError};

#[test]
fn directive_errors_name_the_problem() {
    assert!(
        DirectiveError::EmptyTarget
            .to_string()
            .contains("empty target")
    );
    assert!(
        DirectiveError::UnknownLevel("loud".into())
            .to_string()
            .contains("loud")
    );
}

#[test]
fn init_errors_wrap_directive_errors() {
    let error: InitError = DirectiveError::EmptyTarget.into();
    assert!(matches!(
        error,
        InitError::Directive(DirectiveError::EmptyTarget)
    ));
    assert!(error.to_string().starts_with("invalid directive"));
}

#[test]
fn already_initialised_has_a_message() {
    assert!(
        InitError::AlreadyInitialised
            .to_string()
            .contains("already")
    );
}

#[test]
fn control_errors_say_what_failed() {
    let format = ControlError::Format("expected value".into());
    assert!(format.to_string().starts_with("control file"));
    let directive: ControlError = DirectiveError::UnknownLevel("loud".into()).into();
    assert!(matches!(directive, ControlError::Directive(_)));
    assert!(directive.to_string().contains("loud"));
}
