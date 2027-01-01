# Source documentation

One Markdown page per top-level item in the code. The layout mirrors the source tree:

```text
docs/src/<crate>/<module path>/<file>/<kind>_<name>.md
```

For example, `src/lib.rs` defines `greeting`, so its page is
[`gaia/lib/function_greeting.md`](gaia/lib/function_greeting.md).

Pages follow [docs/templates/item-doc.md](../templates/item-doc.md). The rules are in
[docs/rules/documentation.md](../rules/documentation.md#code-documentation).
`scripts/source/check_source.py` fails when a page is missing.
