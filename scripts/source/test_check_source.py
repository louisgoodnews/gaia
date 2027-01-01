import unittest


from check_source import ITEM, KIND_WORDS, ROOT, has_doc, has_module_comment, mut_self_problems


class ItemPatternTests(unittest.TestCase):
    def test_public_function(self):
        self.assertEqual(ITEM.match("pub fn greeting() -> u8 {").groups(), ("fn", "greeting"))

    def test_restricted_const_fn(self):
        self.assertEqual(ITEM.match("pub(crate) const fn size() {").groups(), ("fn", "size"))

    def test_struct_and_enum(self):
        self.assertEqual(ITEM.match("struct Header {").groups(), ("struct", "Header"))
        self.assertEqual(ITEM.match("pub enum Mode {").groups(), ("enum", "Mode"))

    def test_indented_lines_are_not_top_level(self):
        self.assertIsNone(ITEM.match("    fn nested() {"))

    def test_every_kind_has_a_word(self):
        for kind in ("fn", "struct", "enum", "trait", "type", "const", "static"):
            self.assertIn(kind, KIND_WORDS)


class HasDocTests(unittest.TestCase):
    def test_doc_directly_above(self):
        self.assertTrue(has_doc(["/// Docs.", "fn a() {}"], 1))

    def test_doc_above_attribute(self):
        self.assertTrue(has_doc(["/// Docs.", "#[must_use]", "fn a() {}"], 2))

    def test_missing_doc(self):
        self.assertFalse(has_doc(["let x = 1;", "fn a() {}"], 1))

    def test_blank_line_breaks_the_doc(self):
        self.assertFalse(has_doc(["/// Docs.", "", "fn a() {}"], 2))


class ModuleCommentTests(unittest.TestCase):
    def test_comment_on_first_line(self):
        self.assertTrue(has_module_comment(["//! The module.", "use x;"]))

    def test_blank_lines_before_the_comment_are_allowed(self):
        self.assertTrue(has_module_comment(["", "//! The module."]))

    def test_plain_comment_is_not_a_module_comment(self):
        self.assertFalse(has_module_comment(["// A note.", "//! Later."]))

    def test_no_comment(self):
        self.assertFalse(has_module_comment(["use x;"]))


class MutSelfTests(unittest.TestCase):
    path = ROOT / "crates" / "x" / "src" / "a.rs"

    def test_inherent_method_is_flagged(self):
        lines = ["impl Thing {", "    fn put(&mut self, v: u8) {", "    }", "}"]
        self.assertEqual(len(mut_self_problems(self.path, lines)), 1)

    def test_trait_impl_is_allowed(self):
        lines = ["impl Visit for Thing {", "    fn record(&mut self, v: u8) {", "    }", "}"]
        self.assertEqual(mut_self_problems(self.path, lines), [])

    def test_shared_self_is_allowed(self):
        lines = ["impl Thing {", "    fn get(&self) -> u8 {", "    }", "}"]
        self.assertEqual(mut_self_problems(self.path, lines), [])

    def test_block_ends_at_next_top_level_line(self):
        lines = ["impl Thing {", "    fn get(&self) {", "    }", "}", "fn free(x: &mut u8) {}",
                 "    fn not_in_block(&mut self) {}"]
        self.assertEqual(mut_self_problems(self.path, lines), [])

    def test_free_function_with_mut_reference_is_allowed(self):
        self.assertEqual(mut_self_problems(self.path, ["fn put(f: &mut Thing) {", "}"]), [])


if __name__ == "__main__":
    unittest.main()
