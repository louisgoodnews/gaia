# 0014. The app may depend on the Wayland transport

- **Status:** accepted. Does not supersede [ADR 0012](0012-wayland-host-transport.md) or [ADR 0013](0013-wayland-transport-address.md). Decision record: [DEC-029](../decisions/DEC-029-wayland-app-allow-ffi.md).

## Context

ADR 0012 puts the four Wayland host operations in `gaia.transport` and no other package. Its consequence is that the app, not `gaia.theia`, wires the codecs to that transport. DEC-028 then asks the app to hold the `create_pool` bytes beside the pool descriptor.

The unpushed commit `e07ffceb43d42082e2ed90cc43eff1e891748223` added that dependency without `allow_ffi`. Lint rejected `provide { gaia.transport.Libc, gaia.transport.MapLibc }` in the app test: the package does not declare `.Ffi`. The compiler hint says never `caps: [.Ffi]`. Without an `ffi` block, only `main` or a test can provide a C service, and the service has to come from a dependency with `allow_ffi: true`. The same check then refused `gaia.transport`'s own `Libc` and `std.Unsafe` uses. `docs/rules/blood.md` forbids adding `allow_ffi` without an ADR.

## Decision

1. Package `gaia` may depend on `gaia.transport` with `allow_ffi: true`. The `name` field stays first, so the dependency check still reads the package name.
2. Package `gaia` gains no `ffi` block, no `caps: [.Ffi]`, and no libc symbol. Its caps stay `[.Stdio, .Fs, .Env]`.
3. The four operations and the closed symbol list stay in `gaia.transport`. ADR 0012 decisions 1, 2, and 4 stand. `memmove` stays the ADR 0013 addition. This record does not edit those ADRs.
4. `gaia.theia` does not depend on `gaia.transport` and gains no `ffi` field.
5. This record adds no code. The following pull request may set `allow_ffi: true` on that one dependency, add `pool_fd`, and add the app test. The test does not call `sendmsg`.

## Consequences

Easier: the app can provide `Libc` and `MapLibc` for the transport functions it calls. The libc calls stay in `gaia.transport`.

Harder: a reviewer rejects an `ffi` block on package `gaia`, a new libc symbol, `caps: [.Ffi]`, and a `gaia.theia` dependency on `gaia.transport`.
