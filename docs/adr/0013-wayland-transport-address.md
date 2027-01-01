# 0013. The Wayland transport takes a buffer address with memmove

- **Status:** accepted. Supersedes the symbol list in [ADR 0012](0012-wayland-host-transport.md) decision 2. The rest of
  that record stands. Decision record: [DEC-020](../decisions/DEC-020-wayland-transport-address.md).

## Context

ADR 0012 allows `gaia.transport` to call `sendmsg` and `recvmsg`. Those calls store the address of a caller buffer in
`iov_base`, and the address of that iovec in `msg_iov`. A user crate cannot take that address. `@intrinsic` is rejected
outside the standard library, and `std.rt.atomic_addr` is unbound there. `gaia.prometheus` already solves this for
Vulkan structures: `memmove` of zero bytes returns the destination address (`crates/prometheus/loader.blood`). ADR 0012
did not grant `memmove`.

## Decision

1. The closed `ffi` list for `gaia.transport` is the ADR 0012 list plus `memmove`.
2. `memmove` is only the zero-length address-of pattern. The length argument is 0. The call returns the destination
   address and copies nothing. Payload bytes still move through `sendmsg` and `recvmsg`.
3. The declaration stays in the one raw module of `gaia.transport`, beside the socket calls. It is not a grant to copy
   from or to an unbounded foreign buffer, and it is not the Vulkan loader's symbol list.
4. Decision 4 of ADR 0012 still forbids every other libc symbol, including `dlopen`, `dlsym`, `dlerror`, and
   `@indirect`. `memmove` is the one addition.
5. This record adds no code. The display-socket slice may use the symbol. Mapping stays a later slice.

## Consequences

Easier: the socket crate can name a caller buffer without a standard-library intrinsic. The pattern is the one already
reviewed for `gaia.prometheus`.

Harder: a reviewer must check that every `memmove` length is 0. A non-zero length would be a copy, which this record
does not allow.
