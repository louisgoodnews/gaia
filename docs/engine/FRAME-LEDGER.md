# Frame ledger format

The frame ledger is the record an agent queries to localise a fault (vision 6.9, TASK-022). It lives in
`crates/ledger` as the package `gaia.ledger`. This note fixes the format, the batch size and the measured volume.

## Records and batches

One record covers a batch of `BATCH_FRAMES` = 60 frames, one simulated second at 60 frames a second. Records are
sealed in frame order. Each record is hash-chained to the one before it.

A record's covered bytes, all little-endian, in this order:

| Field          | Bytes | Meaning                                                          |
|----------------|-------|------------------------------------------------------------------|
| format version | 4     | `FORMAT_VERSION` (1). A reader checks it before decoding.         |
| first frame    | 8     | Frame number of the first frame in the record.                   |
| frame count    | 4     | Number of frames in the record.                                  |
| previous hash  | 32    | BLAKE3-256 of the previous record. All zeros for the first one.  |
| frames         | per frame | Repeated once per frame, as below.                           |

Each frame, in order:

| Field        | Bytes | Meaning                                                                      |
|--------------|-------|------------------------------------------------------------------------------|
| frame        | 8     | Frame number.                                                                |
| state hash   | 32    | BLAKE3-256 of the raw positions after the step (`positions_hash`).           |
| entities     | 4     | Entities the frame ran over.                                                 |
| faults       | 4     | Updates that faulted and were skipped (the checked path's count).            |
| system count | 2     | Number of systems that ran in the frame.                                     |
| systems      | 18 each | Per system: id (2), declared write set as a bit set (8), cost in ns (4), budget in ns (4). |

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
- `read_frame(l, frame)`: a copy of one frame's facts, or None.
- `records_in_range(l, from, to)`: copies of the records that overlap `[from, to)`, in frame order.

Lookup is a binary search over the records. Frames still waiting for a full batch are in `open` and are not in any
record until `flush_ledger` seals them.

## Batch size

Sixty frames a record. The per-record header is 48 bytes plus a 32-byte stored hash, which is 80 bytes. Batching
spreads that cost over the frames in the record. The per-frame body is 68 bytes with one system, so the batch size
matters mostly for the first few frames:

| Frames per record | Stored bytes per frame |
|-------------------|------------------------|
| 1                 | 148.0                  |
| 10                | 76.0                   |
| 60 (chosen)       | 69.3                   |
| 600               | 68.1                   |

Sixty halves the volume of a single-frame record and is one hash and one chain link a second. Going to 600 saves
1.2 bytes a frame, and makes a fault wait ten seconds to be sealed.

## Volume measurement

Measured by `crates/ledger/volume_tests.blood`, which runs the M2 scene (4096 entities, the size in
`crates/core/scene_bench.blood`) for one batch of 60 frames with `step_scene_fast`. It appends one system fact per
frame, and computes the state hash with `positions_hash`. The test asserts the covered bytes of the record are
`48 + 60 × 68 = 4128`. With the stored hash the record is 4160 bytes.

- Per frame: 4160 / 60 = **69.3 bytes**.
- Per second at 60 frames a second: 60 × 69.3 = **4160 bytes/s, about 4.1 KB/s** (about 33 kbit/s).

Limits of this measurement:

- It counts bytes only. The 5 percent budget in the vision is a share of frame time, and time is not measured here.
  Nothing has benchmarked the cost of `positions_hash` plus the append against a frame's step time.
- The size does not grow with entity count, because entity facts are summaries (count and faults), not per-entity
  data. A per-entity record would scale with the entity count and is not in this format.
- The size assumes one system fact per frame. Each extra system adds 18 bytes a frame.
- The output is in memory. There is no file or network writer, so disk and transfer cost are not measured.
