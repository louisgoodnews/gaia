# DEC-029: The app dependency on the Wayland transport needs an ADR

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-046, 2027-01-02T04:04:31+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** [docs/adr/0014-app-transport-allow-ffi.md](../adr/0014-app-transport-allow-ffi.md)

## Question

What is the smallest next pull request after the pool descriptor check failed?

## Options

1. **Record the dependency.** An ADR, and no code, lets package `gaia` depend on `gaia.transport` with `allow_ffi: true`. The app gains no `ffi` block, no `caps: [.Ffi]`, and no libc symbol. The getter waits.
2. **Keep the getter inside the transport.** Land `pool_fd` with only the in-package test. Do not add the app dependency. The caller outside `gaia.transport` waits.
3. **Give the app its own symbol list.** Package `gaia` gets an `ffi` block. That is a second grant, not the closed list ADR 0012 already gave `gaia.transport`.

## Decision

Option 1.

## Rationale

AGT-046 quoted `docs/rules/blood.md`: FFI (`ffi`, `allow_ffi`, `allow_callbacks`) must not be added without an ADR. The recorded lint rejected the app test's `provide` of `gaia.transport.Libc` because the dependency did not set `allow_ffi: true`. The hint said never `caps: [.Ffi]`. ADR 0012 already says the app wires the codecs, and that the four operations stay in `gaia.transport`. The missing piece is permission for that one dependency flag. A getter that no caller outside the package can use does not hold the descriptor beside the `create_pool` bytes. A second symbol list on the app is a new `ffi` block and still needs `allow_ffi` on the dependency. The recorded lint did not accept the provide without the flag, so the unmerged getter is not the next pull request.

## Consequences

- This pull request adds ADR 0014 and no code. It does not edit `docs/rules/`. It does not edit ADR 0012 or ADR 0013.
- Package `gaia` may depend on `gaia.transport` with `allow_ffi: true`. The `name` field stays first. The app gains no `ffi` block, no `caps: [.Ffi]`, and no libc symbol. Caps stay `[.Stdio, .Fs, .Env]`.
- `gaia.theia` does not depend on `gaia.transport`. The four operations and the closed symbol list stay in `gaia.transport`.
- The following pull request may set that flag, add `pool_fd`, and add the app test from the unmerged commit. The test does not call `sendmsg`. It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- The ping and pong, generating the core interfaces, the `sendmsg` of these bytes, and `connect` wait.
