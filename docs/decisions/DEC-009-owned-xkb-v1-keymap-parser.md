# DEC-009: Parse compiled XKB v1 keymaps with a Gaia-owned parser

- **Status:** accepted, with conditions
- **Date:** 2027-01-01
- **Decided by:** a decision agent, delegated by the project owner, who asked for the decision to be recorded as accepted at once
- **Research:** [GAP-001](../planning/issues/gaps/GAP-001-keymap-parsing-decision.md) and the sources listed in the agent's report (libxkbcommon documentation, the XKB v1/v2 format notes, and compositor sources)
- **Items affected:** GAP-001, TASK-008, TASK-007
- **ADR:** [ADR 0008](../adr/0008-owned-xkb-v1-keymap-parser.md)

## Question

How does Gaia parse the keyboard keymap a Wayland compositor sends: a Gaia-owned parser, or a libxkbcommon binding?

## Decision

Option A: a Gaia-owned parser for compiled XKB v1 text. libxkbcommon is a dev-time test oracle only, and never ships.

## Conditions

1. Before the parser is written, check the `wl_keyboard` format enum and the NUL rule against the official `wayland.xml`.
   The current sources are secondary.
2. Pass the keymap length with the fd. Do not assume a NUL terminator.
3. Use a per-client keymap fd, mapped privately. Never write to a shared fd.
4. Each supported layout has oracle tests against libxkbcommon output, run in CI only.
5. Whether the dev-only oracle use needs a note in ADR 0002 is a separate decision. It is not decided here.

## Still unverified

- The official `wayland.xml`, as noted in condition 1.
- The line counts of the XKB layout sources and of libxkbcommon. Any size comparison is an estimate until measured.
