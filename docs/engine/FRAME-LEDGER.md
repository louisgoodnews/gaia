# Frame ledger format

The frame ledger is the record an agent queries to localise a fault (vision 6.9, TASK-022). It lives in
`crates/ledger` as the package `gaia.ledger`. This note fixes the format, the batch size and the measured volume.

## Records and batches

One record covers a batch of `BATCH_FRAMES` = 60 frames, one simulated second at 60 frames a second. Records are
sealed in frame order. Each record is hash-chained to the one before it.

Storage (TASK-041): the ledger keeps every appended frame in one flat store, in frame order. A record is a span of that
store: its first frame, the index of its first frame in the store and its frame count. Sealing a record writes no frame
and hashes its bytes in a buffer the ledger reserves, so a run allocates its setup only. The store, the record list and
the hash buffer are reserved by `new_ledger_for(frames)`. The bytes a record hashes are the same as before.

A record's covered bytes, all little-endian, in this order:

| Field          | Bytes | Meaning                                                          |
|----------------|-------|------------------------------------------------------------------|
| format version | 4     | `FORMAT_VERSION` (3). A reader checks it before decoding.         |
| first frame    | 8     | Frame number of the first frame in the record.                   |
| frame count    | 4     | Number of frames in the record.                                  |
| previous hash  | 32    | BLAKE3-256 of the previous record. All zeros for the first one.  |
| frames         | per frame | Repeated once per frame, as below.                           |

Each frame, in order:

| Field        | Bytes | Meaning                                                                      |
|--------------|-------|------------------------------------------------------------------------------|
| frame        | 8     | Frame number.                                                                |
| state hash   | 32    | The loop's step hash after the step (`hash_world_into`, the `Hash` `step_into` returns). |
| entities     | 4     | Entities the frame ran over.                                                 |
| faults       | 4     | Updates that faulted and were skipped (the checked path's count).            |
| system count | 2     | Number of systems that ran in the frame.                                     |
| systems      | 26 each | Per system: id (2), declared write set as a bit set (8), digest (8), cost in ns (4), budget in ns (4). |

## System digest (format version 2)

The digest of a system is a 64-bit fold of the values that system wrote to the world in its own step. It is taken at
the end of each system's step, not once per frame or per component, so two systems that write one component are told
apart. The steps run in the order the loop runs them, and the ledger records the systems in that order.

- The world folds each write (`World.set_velocity`, `World.set_position`) into an open digest. The fold mixes, in
  order, the component tag (`DIGEST_VELOCITY` or `DIGEST_POSITION`), the entity index and the raw value, each by an
  xor and a multiply with the 64-bit FNV prime. Writes to a different component, or in a different order, give a
  different digest. A write that sets a value the entity already had is still a write and is folded in.
- The loop owns each system's digest. Before a system's step it opens the digest (`World.open_system`), so writes made
  before the step are not counted; after the step it closes the digest under the system's id (`World.close_system`).
  A system that wrote nothing closes zero. A scene names its systems only by id, and never closes a digest itself.
- A system that closes or takes digests itself fails the step with `DigestMisrouted`. A step that starts while digests
  are untaken fails with `DigestsNotTaken`, before the world changes, so digests never pile up in the world's list.
- The frame ledger reads the closed digests once per frame with `World.take_digests`, and stores each system's digest
  in its system fact.
## State hash (format version 3)

The state hash of a frame is the loop's step hash for that frame: the `Hash` that `step_into` returns, which is
`hash_world_into` (`crates/phoebe/hash.blood`). It is BLAKE3-256 over, in little-endian order, the world's step count
(8 bytes), its entity count (8 bytes), then for each entity its raw position and raw velocity (8 bytes each). The
ledger copies the bytes of the returned `Hash`; it does not hash the world a second time.

- Version 2 recorded BLAKE3-256 of the raw positions only (`positions_hash`). Version 3 covers the same positions,
  plus the tick, the entity count and the velocities. So a version 3 state hash is not equal to a version 2 state hash
  of the same run, and a version 2 record is not read by a version 3 reader. Nothing is stored on disk yet.
- The loop's trace hash is unchanged in its bytes. The scene's trace digest (`hash_tests.blood`) is not moved.
- `positions_hash` stays in `crates/ledger/state.blood` for the volume measurement. The scene no longer uses it.
- Verification: `verify_chain` checks the state hash through the record hash, since the state hash is among the covered
  bytes. `first_state_mismatch` checks each frame's state hash against a reference, one hash per frame from frame zero,
  and names the first frame that differs, or a frame the ledger lacks. The scene tests use the loop's trace as the
  reference, so the ledger is checked against the loop's own hash.
- The coupling is one-way: the ledger needs a step hash from the caller, and `FrameFact.state_hash` takes it as input. A
  loop path that stops hashing has to hash again before it appends.
- The digest is not cryptographic. It is a localisation aid; the record's BLAKE3 hash is the integrity check.

The localisation rule (`crates/scene/fault_query.blood`): in the first frame where the state hashes differ, the query
names the first system, in step order, whose own digest differs from the clean run's digest for that system. A system
the clean run did not record counts as differing. When no listed digest differs, it names no system. It reads only the
query interface, so it does not fall back to a component bit.

The record's own hash is BLAKE3-256 of the covered bytes, stored after them. It is not part of the covered bytes.

## Chain and verification

- The first record chains from `GENESIS_HASH`, which is 32 zero bytes. Each later record's previous hash is the
  hash of the record before it.
- `verify_chain` checks every record in order from frame zero, and returns `Intact` or the first broken link:
  - `Gap`: the record does not start at the frame after the last one, contains a missing or repeated frame,
    has an invalid batch length or span, invalid system count, or an unrepresentable exclusive end.
  - `PrevHash`: the record does not chain from its predecessor.
  - `RecordHash`: the covered bytes do not match the stored hash. A changed byte shows up here.

`append_frame` fails with `AppendError.FrameSequence` without modifying the ledger when the incoming frame
would break the sequence, and with `InvalidFrame` for an invalid system count. `Intact` describes the sealed prefix only: it is not proof of run completeness or
authorship.

## Query interface

- `record_index_of(l, frame)`: index of the record that holds the frame, or None.
- `read_frame(l, frame)`: a copy of one frame's facts, read from the flat store, or None.
- `records_in_range(l, from, to)`: copies of the records (spans) that overlap `[from, to)`, in frame order; empty or reversed ranges produce no records.
- `frames_of(l, r)`: copies of one record's frames, read from the flat store, in frame order.

Lookup is a binary search over the records. Frames still waiting for a full batch are in the flat store after the last
record's frames and are not in any record until `flush_ledger` seals them.

## Batch size

Sixty frames a record. The per-record header is 48 bytes plus a 32-byte stored hash, which is 80 bytes. Batching
spreads that cost over the frames in the record. The per-frame body is 76 bytes with one system, so the batch size
matters mostly for the first few frames:

| Frames per record | Stored bytes per frame |
|-------------------|------------------------|
| 1                 | 156.0                  |
| 10                | 84.0                   |
| 60 (chosen)       | 77.3                   |
| 600               | 76.1                   |

Sixty halves the volume of a single-frame record and is one hash and one chain link a second. Going to 600 saves
1.2 bytes a frame, and makes a fault wait ten seconds to be sealed.

## Volume measurement

Measured by `crates/ledger/volume_tests.blood`, which runs the M2 scene (4096 entities, the size in
`crates/core/scene_bench.blood`) for one batch of 60 frames with `step_scene_fast`. It appends one system fact per
frame, and computes the state hash with `positions_hash`. The byte count does not depend on which 32 bytes are
stored, so the measurement holds for version 3. The test asserts the covered bytes of the record are
`48 + 60 × 76 = 4608`. With the stored hash the record is 4640 bytes.

- Per frame: 4640 / 60 = **77.3 bytes** (69.3 in format version 1, before the digest).
- Per second at 60 frames a second: 60 × 77.3 = **4640 bytes/s, about 4.6 KB/s** (about 37 kbit/s).
- The two-system scene the fault harness records (kick and motion) is 50 + 2 × 26 = 102 covered bytes a frame, plus the
  amortised 80 bytes of record header and hash, so **103.3 bytes a frame** (87.3 in format version 1). This is
  arithmetic on the layout, not a separate measurement.

Limits of this measurement:

- It counts bytes only. The 5 percent budget in the vision is a share of frame time, and time is not measured here.
  Nothing has benchmarked the cost of the append against a frame's step time in the ledger's own path. GAP-027 measured
  the ledger's work before and after the reuse (isolated benches, not in this file).
- The size does not grow with entity count, because entity facts are summaries (count and faults), not per-entity
  data. A per-entity record would scale with the entity count and is not in this format.
- The size assumes one system fact per frame. Each extra system adds 26 bytes a frame.
- The output is in memory. There is no file or network writer, so disk and transfer cost are not measured.

## Causal fact stream continuity (ADR 0011, `CAUSAL_FORMAT_VERSION == 1`)

This section is the specification. `gaia.ledger` still writes only the `FORMAT_VERSION == 3` batch ledger.
TASK-045 adds the causal fact stream beside it. The new stream must not change `FORMAT_VERSION == 3` record sizes.

### Causal records and non-hashed telemetry

- **`CausalFact` (60 serialized bytes):** records `fact_id: u64`, `has_parent: bool`, `causal_parent: u64` (`0` when
  `has_parent == false`), `frame: u64`, `namespace_id: u16`, `system_id: u16`, `stream_id: u16`, `sequence: u32`,
  `stage_tag: u8` (`0` = Input, `1` = System, `2` = Fact, `3` = Reactive, `4` = StateHash), `entity: u64`,
  `value_a: i64`, and `value_b: i64`.
- **`fact_id` derivation:** deterministic non-zero `u64` computed at `emit` time by a full-width SplitMix64 cascade over
  `(frame, stream_id, namespace_id, system_id, sequence)` — independent of registration order and wall-clock time.
- **`DispatchSummary` (34 hashed serialized bytes):** records `frame: u64`, `phase_id: u16`, `stream_id: u16`,
  `event_count: u32`, `consumer_count: u16`, `consumers: [u16; 4]`, typed `outcome: DispatchOutcome` (`Ok`, `Overflow`,
  `AccessDenied`, `InvalidParent`, `StaleStream`), `error_count: u16`, and performance telemetry `cost_ns: u32` and
  `budget_ns: u32`.
- **Non-hashed `cost_ns` rule:** `cost_ns` is strictly non-hashed telemetry. `causal_frame_hash_into` NEVER writes
  `cost_ns` into its BLAKE3-256 input buffer, so timing fluctuations never alter simulation or causal hashes.
- **Canonical frame sealing (`seal_causal_frame`):** this is the cross-stream fact order, not a replacement for the
  event tie-break. Within one `EventStream<T>` the tie-break stays (`namespace_id`, `system_id`, `sequence`) after
  `frame`. `stream_id` only separates facts from different streams. The seal sorts each summary's
  `consumers[0..consumer_count]` ascending by `system_id`, sorts the frame's `CausalFact` slice by
  `(frame, stream_id, namespace_id, system_id, sequence)` ascending,
  sorts the frame's `DispatchSummary` slice by `(phase_id, stream_id, outcome_code(outcome), event_count, consumer_count, consumers[0..4])`
  ascending, hashes `CAUSAL_FORMAT_VERSION` + `frame` + `prev_hash` + `state_hash` + canonicalized facts + canonicalized
  hashed summary fields into a pre-sized scratch buffer (`new_causal_ledger_for`), and chains `prev_hash` from the prior
  `CausalFrame.causal_hash` (or `GENESIS_HASH` for frame 0).

### Verification and causal lineage queries

- `verify_causal_chain(l)` mirrors `verify_chain` and reports `Intact` or the first `Gap`, `PrevHash`, or `RecordHash`
  break.
- `find_fact(l, fact_id)`, `lineage_of(l, fact_id)`, `frame_lineage(l, frame)`, and `first_causal_divergence(a, b)`
  reconstruct ordered root-to-leaf `Input -> System -> Fact -> StateHash` chains by joining each `CausalFact` with its
  `DispatchSummary` on `(frame, stream_id, stage_tag == phase_id)` (falling back to `(frame, stream_id)`).
- TASK-046 adds a versioned `query_lineage` command (`QUERY_LINEAGE_VERSION == 1`) under `Command.ReadFrames`
  so agents can trace a `fact_id` or diverging `frame` in one lookup. The protocol does not expose it yet.
