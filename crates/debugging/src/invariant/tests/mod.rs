//! Unit tests for `invariant`.

#[test]
fn a_true_condition_does_not_panic() {
    crate::invariant!(2 > 1, "two is greater than one");
}

#[test]
#[cfg(any(debug_assertions, feature = "invariants"))]
#[should_panic(expected = "invariant violated: two is less than one")]
fn a_false_condition_panics_with_its_name() {
    crate::invariant!(2 < 1, "two is less than one");
}

#[test]
fn a_false_condition_panics_exactly_when_checks_are_enabled() {
    let panicked = std::panic::catch_unwind(|| crate::invariant!(2 < 1, "never holds")).is_err();
    assert_eq!(panicked, crate::__invariants_enabled());
}

#[test]
fn checks_are_enabled_in_debug_builds_or_with_the_feature() {
    assert_eq!(
        crate::__invariants_enabled(),
        cfg!(debug_assertions) || cfg!(feature = "invariants")
    );
}
