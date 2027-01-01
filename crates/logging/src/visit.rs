//! A `Visit` wrapper that hides the value of each sensitive field before the formatter sees it.

use tracing::field::{Field, Visit};

use crate::redact::PLACEHOLDER;
use crate::sensitive::is_sensitive_name;

/// Forwards each recorded field to `inner`. A field whose name is sensitive is forwarded as
/// [`PLACEHOLDER`] text, so the formatter writes the same field with a hidden value.
pub(crate) struct RedactingVisitor<'a, V> {
    /// The formatter's visitor, which writes the fields in its own format.
    inner: &'a mut V,
    /// Extra sensitive words from the configuration.
    extra: &'a [String],
}

impl<'a, V: Visit> RedactingVisitor<'a, V> {
    /// Wraps `inner`. `extra` holds the extra sensitive words from `LogConfig::sensitive_fields`.
    pub(crate) fn new(inner: &'a mut V, extra: &'a [String]) -> Self {
        Self { inner, extra }
    }

    /// Returns true when the value of `field` must be hidden.
    fn hides(&self, field: &Field) -> bool {
        is_sensitive_name(field.name(), self.extra)
    }
}

impl<V: Visit> Visit for RedactingVisitor<'_, V> {
    fn record_f64(&mut self, field: &Field, value: f64) {
        if self.hides(field) {
            self.inner.record_str(field, PLACEHOLDER);
        } else {
            self.inner.record_f64(field, value);
        }
    }

    fn record_i64(&mut self, field: &Field, value: i64) {
        if self.hides(field) {
            self.inner.record_str(field, PLACEHOLDER);
        } else {
            self.inner.record_i64(field, value);
        }
    }

    fn record_u64(&mut self, field: &Field, value: u64) {
        if self.hides(field) {
            self.inner.record_str(field, PLACEHOLDER);
        } else {
            self.inner.record_u64(field, value);
        }
    }

    fn record_i128(&mut self, field: &Field, value: i128) {
        if self.hides(field) {
            self.inner.record_str(field, PLACEHOLDER);
        } else {
            self.inner.record_i128(field, value);
        }
    }

    fn record_u128(&mut self, field: &Field, value: u128) {
        if self.hides(field) {
            self.inner.record_str(field, PLACEHOLDER);
        } else {
            self.inner.record_u128(field, value);
        }
    }

    fn record_bool(&mut self, field: &Field, value: bool) {
        if self.hides(field) {
            self.inner.record_str(field, PLACEHOLDER);
        } else {
            self.inner.record_bool(field, value);
        }
    }

    fn record_str(&mut self, field: &Field, value: &str) {
        if self.hides(field) {
            self.inner.record_str(field, PLACEHOLDER);
        } else {
            self.inner.record_str(field, value);
        }
    }

    fn record_bytes(&mut self, field: &Field, value: &[u8]) {
        if self.hides(field) {
            self.inner.record_str(field, PLACEHOLDER);
        } else {
            self.inner.record_bytes(field, value);
        }
    }

    fn record_error(&mut self, field: &Field, value: &(dyn std::error::Error + 'static)) {
        if self.hides(field) {
            self.inner.record_str(field, PLACEHOLDER);
        } else {
            self.inner.record_error(field, value);
        }
    }

    fn record_debug(&mut self, field: &Field, value: &dyn std::fmt::Debug) {
        if self.hides(field) {
            self.inner.record_str(field, PLACEHOLDER);
        } else {
            self.inner.record_debug(field, value);
        }
    }
}

#[cfg(test)]
mod tests;
