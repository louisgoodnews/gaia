# 0007. A Gaia-owned streamable, content-addressed asset container

- **Status:** accepted. Decision record: [DEC-007](../decisions/DEC-007-gpak-content-addressed-container.md).

## Context

Assets must stream, deduplicate across packs, and be inspectable by agents without a binary viewer. glTF and KTX2
are public Khronos formats, good for import, but they are not designed for content addressing or streaming.
Hash identity needs a cryptographic hash, and Blood's `std.crypto` is unaudited.

## Decision

Gaia defines `.gpak`, its container format.

- A fixed-size index at the start, so any section is one seek or range request away. Chunks are aligned to at least
  64 bytes, and 256 bytes for buffer data.
- Every chunk is named by BLAKE3-256 of its uncompressed bytes. Gaia implements BLAKE3 in `crates/core`, with the
  official test vectors. Identity never uses a non-cryptographic hash.
- The manifest is JSON through `std.json`. `gaia inspect` prints the index and section types as text.
- TLV-style sections. Readers must skip unknown sections. One codec, raw, is required, so every reader can load every
  pack. Compression comes later, as an optional codec.
- glTF and KTX2 are import formats only.

## Consequences

Easier: identical meshes and textures are stored once; agents read packs as text; streaming has one well-defined path.

Harder: the format must be specified and tested as carefully as code. The first version stays minimal to avoid
over-design. In-place editing of large packs would need a different layout, and would be a new ADR.
