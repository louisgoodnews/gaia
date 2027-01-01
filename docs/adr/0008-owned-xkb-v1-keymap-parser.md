# 0008. Parse compiled XKB v1 keymaps with a Gaia-owned parser

- **Status:** accepted. Decision record: [DEC-009](../decisions/DEC-009-owned-xkb-v1-keymap-parser.md).

## Context

Wayland sends the keyboard keymap to clients as compiled XKB text, through the `wl_keyboard.keymap` event. Compositors
produce it with `xkb_keymap_get_as_string()`, so the client never needs includes or layout lookup. ADR 0002 allows no
outside library, and libxkbcommon is not one of the allowed system interfaces. Its XKB v2 format and serialisation are
still changing.

## Decision

Gaia parses the v1 text that compositors send, in its own Blood module inside `crates/theia`.

- Gaia owns the lexer and parser for the sections `xkb_keycodes`, `xkb_types`, `xkb_compat` and `xkb_symbols`; the
  level mapping for key types; modifier maps; and the modifier-affecting actions (`SetMods`, `LatchMods`, `LockMods`,
  and group switching).
- The keysym name table is generated from the checked-in X keysym header (MIT, the same licence as the Wayland XML),
  and is data, not logic.
- No compile step, no RMLVO names, no `include` resolution.
- libxkbcommon may be used in CI only as a dev-time test oracle, to produce reference keysym output for US and one other
  layout. It never ships.

## Consequences

Easier: one owned, readable keymap path, pinned to the v1 shape that compositors emit.

Harder: the keysym table is large; each layout needs oracle tests. Out of scope: Compose and dead keys, RMLVO compilation,
v2 support, serialisation, legacy X11 features, and keymaps a compositor does not send as v1 text.

Not yet verified: the `wl_keyboard` format enum and the NUL rule come from secondary sources and must be checked against
the official `wayland.xml` before the parser is written. The size estimate for the subset is unmeasured.
