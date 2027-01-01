# 0002. Every dependency is part of Gaia

- **Status:** accepted. Decision record: [DEC-002](../decisions/DEC-002-dependency-sovereignty.md).

## Context

Gaia is meant to outlive the projects it would otherwise depend on, and Blood is pre-alpha: its package
ecosystem, its APIs and its toolchain may change under the engine. Blood's own `pkg/` directory has packages
for GPU hosts, shaders and crypto, but none is a GPU backend, and several are unaudited.

## Decision

Gaia does not adopt third-party libraries by default. It implements what it needs in its own packages, with its own
tests and budgets.

- Outside Gaia are only the Blood toolchain and its `std` (part of the language), and the platform's system
  interfaces: the Linux kernel ABI, the Vulkan loader ABI and the Wayland protocols.
- Gaia reaches the system interfaces through bindings it owns, generated from the public specifications and
  checked in, so that a change of Blood or of a driver is a reviewed diff.
- A `pkg/` package from Blood may be used only by a new ADR that names why Gaia cannot reasonably own the code,
  and what would replace it.

## Consequences

Easier: the engine's speed, licence and behaviour are decided by the project alone; a change of language or
platform touches Gaia's bindings, not many outside projects; agents can read every line a module depends on.

Harder: Gaia writes more code and must keep it correct; each owned package needs its own tests and documentation.
The one known exception that may be needed later is a system library for keyboard layouts (ADR 0005), which
needs a decision of its own.
