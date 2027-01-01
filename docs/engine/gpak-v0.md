# gpak version 0

This is the normative byte layout of a `.gpak` file at version 0. [TASK-014](../planning/issues/tasks/TASK-014-gpak-reader-writer-and-gaia-inspect.md) implements this file and no other layout. The decision is [ADR 0007](../adr/0007-gpak-content-addressed-container.md) and [DEC-007](../decisions/DEC-007-gpak-content-addressed-container.md). The binding rules are [contract section 8](CONTRACT.md).

All multi-byte integers are little-endian, unsigned, and packed. There is no padding inside the header or inside an index entry. The hash function is `gaia.core.blake3_256` in `crates/core/blake3_hash.blood`: BLAKE3-256 of the bytes it is given. No other hash is a chunk identity.

A file is three regions, in order:

1. A header of 64 bytes.
2. An index of `section_count` entries, each 64 bytes, starting at byte 64.
3. A payload area. Chunks are stored in index order. Each chunk starts at an absolute file offset that is a multiple of that entry's `align`. Padding bytes between chunks are `0x00`. Padding is not hashed.

`payload_offset` is `64 + section_count * 64`, computed in a 64-bit integer. The product fits for every `u32` `section_count`. The header and the index occupy bytes `[0, payload_offset)`. The payload occupies bytes from `payload_offset` through the last byte of the last chunk. A writer ends the file on that byte. A reader rejects a shorter file and rejects trailing bytes after that byte.

## Header

Offsets are from the start of the file.

| Offset | Type | Name | Value |
|---:|---|---|---|
| 0 | 4 bytes | magic | `0x47 0x50 0x41 0x4B` (`GPAK`) |
| 4 | u16 | version | 0 |
| 6 | u16 | header_bytes | 64 |
| 8 | u16 | flags | 0 |
| 10 | u16 | reserved0 | 0 |
| 12 | u32 | section_count | number of index entries |
| 16 | u64 | index_offset | 64 |
| 24 | u32 | index_entry_bytes | 64 |
| 28 | u32 | reserved1 | 0 |
| 32 | u64 | payload_offset | `64 + section_count * 64` |
| 40 | 24 bytes | reserved2 | all zeros |

`version` 0 is the only version this layout defines. A different version is not skipped: the fields above are not guaranteed for any other version. Unknown *sections* inside a version-0 file are skipped, as below. Unknown *versions* are not.

`flags` has no defined bit. A writer stores 0. A reader rejects any other value.

## Index entry

Offsets are from the start of that entry. Entry `i` begins at file offset `64 + i * 64`.

| Offset | Type | Name | Meaning |
|---:|---|---|---|
| 0 | 32 bytes | hash | BLAKE3-256 of the uncompressed payload, raw bytes, not hex |
| 32 | u64 | offset | absolute file offset of the payload |
| 40 | u64 | length | uncompressed length |
| 48 | u64 | stored_length | on-disk length. For raw, equal to `length` |
| 56 | u16 | codec | 0 = raw |
| 58 | u16 | section_type | see below |
| 60 | u16 | align | 64 or 256 for the types this version defines |
| 62 | u16 | reserved | 0 |

The 32-byte `hash` is the identity of the uncompressed payload. It is not the hash of the index entry, of the padding, or of the file.

## Section types and codec

| `section_type` | Name | `align` | Codec a reader decodes |
|---:|---|---:|---|
| 1 | manifest | 64 | 0, raw |
| 2 | buffer | 256 | 0, raw |

- A pack has exactly one manifest, and it is index entry 0.
- Any other `section_type`, including 0, is unknown. A reader skips that section. It does not fail the pack because the type is unknown, and it does not fail because that section's codec is unknown.
- Codec other than 0 on a section the reader understands (type 1 or type 2) is a named error. Raw is the only codec version 0 can decode.
- A writer that implements this document emits only types 1 and 2, and only codec 0.

Codec 0 stores the uncompressed bytes. `stored_length` equals `length`. Those bytes are the hash input.

## Where a chunk sits

Walk the index in order. `cursor` starts at `payload_offset`.

- For each entry, if `cursor` is not a multiple of that entry's `align`, move `cursor` forward to the next multiple and fill the gap with `0x00`.
- That `cursor` is the entry's `offset`. Write `stored_length` bytes. Set `cursor` to `offset + stored_length`.
- Do not insert any other padding. The file ends when the last entry has been written.

`payload_offset` is always a multiple of 64, so the manifest, which is entry 0 and aligned to 64, always starts at `payload_offset`. A buffer is aligned to 256, so it may start later than the manifest ends. A zero-length payload is allowed: it occupies no bytes, and the next chunk is placed from the same `cursor`.

Bytes in a padding gap are not part of any hash.

## Manifest

The manifest payload is UTF-8 JSON, compact, with no insignificant whitespace and no byte-order mark. Keys appear in the order below and nowhere else. One asset looks like this:

```json
{"format":"gpak","version":0,"assets":[{"name":"dot","type":"blob","hash":"<64 lowercase hex chars>"}]}
```

`assets` may be empty:

```json
{"format":"gpak","version":0,"assets":[]}
```

The canonical bytes are:

- Top-level keys, in order: `format`, `version`, `assets`.
- `format` is the string `gpak`. `version` is the JSON number `0`, written as one digit. `assets` is an array.
- Each asset is an object with keys `name`, `type`, `hash`, in that order. `type` is the string `blob`. `hash` is 64 digits from `0123456789abcdef`.
- No spaces. Tokens are separated only by the JSON punctuation `{`, `}`, `[`, `]`, `:`, and `,`.
- A string is `"` , then its content, then `"`. Quotation mark (U+0022) is written `\"`. Reverse solidus (U+005C) is written `\\`. Each scalar value U+0000 through U+001F is written `\u00` and two lowercase hex digits. Every other scalar value is written as its UTF-8 bytes, with no `\u` escape. Solidus is not escaped.

The manifest's own index hash is BLAKE3-256 of those exact JSON bytes. It is not a hash of the assets, and it is not the empty-input digest unless the JSON bytes are empty, which they are not.

## Assets, identity, and chunking

These rules are normative.

- The identity of a chunk is BLAKE3-256 of its uncompressed bytes. Do not use any other hash. The digest of a zero-length input is `af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`, the value `crates/core/blake3_tests.blood` locks. That constant is not the hash of the empty manifest. The empty manifest's hash is the hash of its JSON, given in the test vectors.
- There is no content-defined chunking. Each asset payload is one buffer chunk. [GAP-014](../planning/issues/gaps/GAP-014-what-chunk-size-does-content-defined-chunking-use.md) left the chunk size unmeasured: no binary assets exist, so no size was chosen. Version 0 must not bake a chunk size into a name, a section type, the manifest, or a file name.
- The writer stores one buffer section per distinct payload hash. Identical uncompressed bytes are stored once. Several assets may name the same hash. Buffer sections follow the manifest in the order those hashes first appear in `assets`. A writer emits no buffer that no asset names.
- A reader accepts a buffer that no asset names. It rejects two buffer sections with the same hash. Each asset's `hash` must be the hash of exactly one buffer section.
- Asset `type` in version 0 is the string `blob` only.
- Asset `name` is non-empty UTF-8, unique in the pack, and contains no `/` (U+002F) and no NUL (U+0000). Uniqueness and those two bans are on the decoded scalar values, with no Unicode normalization. There is no maximum length beyond what fits in the file.
- Asset `hash` is the BLAKE3-256 of that asset's uncompressed buffer, written as 64 lowercase hex digits. Those digits decode to the 32-byte `hash` of the buffer section.

## What a reader checks

Each failure has one of the names below. The reader reports the first failure in this order and does not keep going.

Header, in order: a file shorter than 64 bytes is `BadHeader`; then `BadMagic`, `BadVersion`, `BadHeader` (if `header_bytes` is not 64), `BadFlags`, `BadReserved` (`reserved0`), `BadIndex` (`index_offset` is not 64), `BadIndex` (`index_entry_bytes` is not 64), `BadReserved` (`reserved1`), `BadReserved` (`reserved2`), `BadLayout` (if `payload_offset` is not `64 + section_count * 64`), `BadIndex` (if the file is shorter than `payload_offset`). Then `BadManifest` if `section_count` is 0, because entry 0 is the manifest.

Then each index entry, in order. Inside one entry the order is:

1. `BadReserved` if `reserved` is not 0.
2. `BadManifest` if entry 0 is not type 1, or if a later entry is type 1.
3. `BadAlign` if `align` is 0, if a manifest's `align` is not 64, or if a buffer's `align` is not 256. An unknown type may use any non-zero `align`.
4. `BadCodec` if the type is 1 or 2 and `codec` is not 0. An unknown type with an unknown codec is not `BadCodec`.
5. Move `cursor` as the placement rules say. `BadLayout` if that addition would wrap, if the file ends before the aligned `cursor`, if `offset` is not that `cursor`, or if any padding byte in the gap is not `0x00`.
6. `BadLayout` if `offset + stored_length` wraps or extends past the end of the file. A `stored_length` of 0 is inside the file when `offset` is at most the file length.
7. If `codec` is 0, including on an unknown section type: `BadLayout` when `stored_length` is not `length`, then `BadHash` when `hash` is not BLAKE3-256 of those `length` bytes. If the type is unknown and `codec` is not 0, skip this step. The stored range was already checked. Do not hash stored bytes that version 0 cannot decode, and do not fail the pack.

After the last entry, `BadLayout` if `cursor` is not the file length. Then `BadLayout` if two type-2 entries have the same `hash`.

Then the manifest payload. `BadManifest` if those bytes are not the canonical JSON above. `BadAsset` if a decoded name is empty, contains `/` or NUL, or is repeated; if an asset `hash` is not the `hash` of exactly one type-2 section; or if that section's payload is not the bytes the asset names. The type and the hex alphabet are part of the canonical JSON, so a wrong type or an uppercase hex digit is `BadManifest`, not `BadAsset`.

`BadHash` is the name of a hash mismatch. `BadCodec` is the name of a codec other than 0 on a section the reader understands.

## `gaia inspect`

`gaia inspect <file>` prints the index as text. `gaia inspect <file> --json` prints one JSON object. Both run the reader checks first. On failure, stdout is empty, stderr is the error name and a newline, and the exit status is 1. On success the exit status is 0 and stderr is empty.

Text mode is one section per line, index order, no wrapping, no spaces at the ends of lines, and a newline after every line including the last:

```text
gpak 0
sections <count>
manifest <64 hex> offset=<u64> length=<u64> codec=raw
buffer <64 hex> offset=<u64> length=<u64> codec=raw
```

`<count>`, `offset` and `length` are decimal, with no sign and no leading zeros. The hex is the 32-byte hash, lowercase. Type 1 prints `manifest`. Type 2 prints `buffer`. Any other type prints `section-<decimal>` with the type's decimal value and no leading zeros. Codec 0 prints `codec=raw`. Any other codec prints `codec=codec-<decimal>` the same way. A skipped section is still printed.

`--json` prints one compact object and a trailing newline. Keys are `version`, then `sections`. Each section object has keys `type`, `hash`, `offset`, `length`, `codec`, in that order. `version`, `offset` and `length` are JSON numbers. `hash` is a string of 64 lowercase hex digits. `type` and `codec` use the same tokens as the text form (`manifest`, `buffer`, `section-<decimal>`, `raw`, `codec-<decimal>`). Sections are in index order. The shape is:

```json
{"version":0,"sections":[{"type":"manifest","hash":"<hex>","offset":0,"length":0,"codec":"raw"}]}
```

The zeros in that shape are the key positions, not a requirement that a real section sit at offset 0.

## Test vectors

Both vectors are the writer output for the inputs printed here. Recompute every hash with `gaia.core.blake3_256` over the payload bytes given. Do not substitute the empty-input digest for a manifest hash.

### Empty pack

The only payload is the manifest. Its bytes are exactly these 41 bytes:

```text
{"format":"gpak","version":0,"assets":[]}
```

BLAKE3-256 of those bytes is `65ccb5101d3ea8da6508106298c2fa5ac9085276372d89312fcd0b2a365b57cb`.

`section_count` is 1. `payload_offset` is 128, which is a multiple of 64, so the manifest starts at byte 128 and there is no padding. The file is 169 bytes: 128 plus 41. The one index entry is type 1, codec 0, align 64, `offset` 128, `length` 41, `stored_length` 41, `reserved` 0.

`gaia inspect` prints:

```text
gpak 0
sections 1
manifest 65ccb5101d3ea8da6508106298c2fa5ac9085276372d89312fcd0b2a365b57cb offset=128 length=41 codec=raw
```

`gaia inspect --json` prints this and a newline:

```json
{"version":0,"sections":[{"type":"manifest","hash":"65ccb5101d3ea8da6508106298c2fa5ac9085276372d89312fcd0b2a365b57cb","offset":128,"length":41,"codec":"raw"}]}
```

The file, hex, 16 bytes a line:

```text
0000  47 50 41 4b 00 00 40 00 00 00 00 00 01 00 00 00
0010  40 00 00 00 00 00 00 00 40 00 00 00 00 00 00 00
0020  80 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0030  00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0040  65 cc b5 10 1d 3e a8 da 65 08 10 62 98 c2 fa 5a
0050  c9 08 52 76 37 2d 89 31 2f cd 0b 2a 36 5b 57 cb
0060  80 00 00 00 00 00 00 00 29 00 00 00 00 00 00 00
0070  29 00 00 00 00 00 00 00 00 00 01 00 40 00 00 00
0080  7b 22 66 6f 72 6d 61 74 22 3a 22 67 70 61 6b 22
0090  2c 22 76 65 72 73 69 6f 6e 22 3a 30 2c 22 61 73
00a0  73 65 74 73 22 3a 5b 5d 7d
```

### One asset, `dot`

The asset name is `dot`, the type is `blob`, and the uncompressed payload is the three bytes `0x01 0x02 0x03`.

BLAKE3-256 of those three bytes is `b177ec1bf26dfb3b7010d473e6d44713b29b765b99c6e60ecbfae742de496543`.

The manifest is exactly these 143 bytes:

```text
{"format":"gpak","version":0,"assets":[{"name":"dot","type":"blob","hash":"b177ec1bf26dfb3b7010d473e6d44713b29b765b99c6e60ecbfae742de496543"}]}
```

BLAKE3-256 of those 143 bytes is `5e3ac0a3f4a975b45decd9fac0ec3635f2e23c16b3c78a193dad659449e98878`.

`section_count` is 2. `payload_offset` is 192. The manifest is entry 0: type 1, codec 0, align 64, `offset` 192, `length` 143, `stored_length` 143. It occupies bytes 192 through 334.

The next multiple of 256 at or after byte 335 is 512. Bytes 335 through 511 are `0x00`. That is 177 padding bytes. They are not hashed. The buffer is entry 1: type 2, codec 0, align 256, `offset` 512, `length` 3, `stored_length` 3, payload `0x01 0x02 0x03`. The file is 515 bytes.

`gaia inspect` prints:

```text
gpak 0
sections 2
manifest 5e3ac0a3f4a975b45decd9fac0ec3635f2e23c16b3c78a193dad659449e98878 offset=192 length=143 codec=raw
buffer b177ec1bf26dfb3b7010d473e6d44713b29b765b99c6e60ecbfae742de496543 offset=512 length=3 codec=raw
```

`gaia inspect --json` prints this and a newline:

```json
{"version":0,"sections":[{"type":"manifest","hash":"5e3ac0a3f4a975b45decd9fac0ec3635f2e23c16b3c78a193dad659449e98878","offset":192,"length":143,"codec":"raw"},{"type":"buffer","hash":"b177ec1bf26dfb3b7010d473e6d44713b29b765b99c6e60ecbfae742de496543","offset":512,"length":3,"codec":"raw"}]}
```

Header and index, hex:

```text
0000  47 50 41 4b 00 00 40 00 00 00 00 00 02 00 00 00
0010  40 00 00 00 00 00 00 00 40 00 00 00 00 00 00 00
0020  c0 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0030  00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0040  5e 3a c0 a3 f4 a9 75 b4 5d ec d9 fa c0 ec 36 35
0050  f2 e2 3c 16 b3 c7 8a 19 3d ad 65 94 49 e9 88 78
0060  c0 00 00 00 00 00 00 00 8f 00 00 00 00 00 00 00
0070  8f 00 00 00 00 00 00 00 00 00 01 00 40 00 00 00
0080  b1 77 ec 1b f2 6d fb 3b 70 10 d4 73 e6 d4 47 13
0090  b2 9b 76 5b 99 c6 e6 0e cb fa e7 42 de 49 65 43
00a0  00 02 00 00 00 00 00 00 03 00 00 00 00 00 00 00
00b0  03 00 00 00 00 00 00 00 00 00 02 00 00 01 00 00
```

The manifest starts at `0xc0`. Its last bytes and the first padding byte are:

```text
0140  37 34 32 64 65 34 39 36 35 34 33 22 7d 5d 7d 00
```

`0x14e` is the last manifest byte (`}`). `0x14f` through `0x1ff` are `0x00`. Byte `0x200` starts the buffer: `01 02 03`.

## Out of scope

Version 0 does not define compression, content-defined chunking, glTF, KTX2, hot reload, or in-place edits. glTF and KTX2 stay import formats. A later codec would be optional and would not replace raw. In-place editing of a pack is a different layout and needs its own ADR.
