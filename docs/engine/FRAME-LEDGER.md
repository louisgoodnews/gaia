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
  - `Gap`: the record does not start at the frame after the last one. A dropped record shows up here.
  - `PrevHash`: the record does not chain from its predecessor.
  - `RecordHash`: the covered bytes do not match the stored hash. A changed byte shows up here.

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
