# DEC-017: The first M6 slice is an off-path chunked Merkle root

- **Status:** accepted
- **Date:** 2027-01-01
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH EPIC-030` from AGT-025, 2027-01-01T23:48:55+01:00
- **Items affected:** EPIC-030, STORY-034
- **ADR:** none

## Question

EPIC-030 and STORY-034 have both MS-006 exit lines and no child tasks. What is the first pull request?

## Options

1. **Off-path chunked Merkle root and one-pass bisection.** Add the root beside `hash_world_into` in `gaia.phoebe`. Do not call it from `step_into`. Keep the whole-world hash, format 3, and the causal ledger. Rollback waits.
2. **Mid-run snapshot rollback, checked by `hash_world_into`.** Copy tick, position, and velocity, restore, and continue the M2 script. No Merkle root.
3. **Incremental dirty root on the write path.** Refresh the root from `step_into` using dirty flags. Every position chunk is dirty every frame, so the skip is small and a missed write is a false root.

## Decision

Option 1.

## Rationale

Rollback does not depend on the Merkle root, and `replay()` already resimulates from frame 0. The root is what makes the desync exit line testable on one machine. Option 3 waits until a scene is actually sparse. GAP-012 and DEC-015 already choose a chunked Merkle root beside the whole-world hash. That is enough. This slice does not need an ADR.

The root is not the step hash. Leaves are BLAKE3 of a leaf prefix, the existing `DIGEST_POSITION` or `DIGEST_VELOCITY` tag, the chunk index, and that chunk's raw `i64` values in entity order, little-endian, with no zero padding. `MERKLE_CHUNK_ENTITIES` is 64. An odd child is promoted unchanged. Child hashes are concatenated under a node prefix. The world root is the node of the position root then the velocity root. No XOR. The root does not include the tick. Bisection walks that tree once, then the entities of the one differing chunk, and returns the component and the entity. The caller owns the scratch. The root is not stored in a ledger.

## Consequences

- The writer claims STORY-034 and does not mark STORY-034 or EPIC-030 done.
- The slice does not add rollback, dirty flags, matchmaking, a second machine, a new crate, `gaia.tethys`, or Blood `pkg/merkle`.
- Snapshot rollback is the following slice on the same story. It also needs no ADR. Reversible simulation would, and this decision does not adopt it.
- `hash_world_into` stays byte-identical, so format 3 and the scene hash tests stay valid.
