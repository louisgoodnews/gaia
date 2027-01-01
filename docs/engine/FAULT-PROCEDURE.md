# Fault localisation procedure (MS-002 criterion 3, TASK-023)

This record fixes the scripted procedure that names the system and frame of an injected fault, and the fault table it is
scored on. It was written and committed before the procedure was checked against the code and before the final score was
taken. The score, and any change to the procedure made after this commit, are recorded below with their commit.

Criterion 3 of MS-002 reads: a fixed scripted query procedure, which sees only the frame ledger's query interface and makes
at most five calls per fault, names the correct system and frame in at least 18 of the 20 injected faults. The procedure and
the fault table are fixed before the score is taken. Reading criterion 3 as a scripted procedure is the decision in GAP-008.

## 1. Inputs

The procedure takes two ledgers and nothing else:

- the **faulty ledger**: the frame ledger of a run with one injected fault;
- the **reference ledger**: the frame ledger of the fault-free run of the same scene (`clean_fault()` in
  `crates/scene/fault_model.blood`).

## 2. What the procedure may see

The procedure sees only the frame ledger's query interface, as defined in `docs/engine/FRAME-LEDGER.md` and implemented in
`crates/ledger/query.blood`:

- `records_in_range(l, from, to)`: copies of the records that overlap `[from, to)`;
- `read_frame(l, frame)`: a copy of one frame's facts;
- `record_index_of(l, frame)`: the index of the record that holds a frame;

and the values those calls return, read through their fields as the format note declares them: a record's frames, a
frame's `frame`, `state_hash` and `systems`, and a system fact's `system` and `digest`.

The procedure does not see the world, the trace, the fault table, the manifests, the scene's constants (frame count, system
ids, component bits), or the ground truth. It does not read a ledger's internal fields other than through the calls above.
The system ids in the ledger are opaque numbers to the procedure; it names an id, and the scoring maps ids to systems.

## 3. Call limit

The procedure makes at most five query calls per fault. The rule as fixed here: two `records_in_range` calls (one per ledger,
over the whole ledger) and at most one `read_frame` call. The maximum is three calls. Each call counts, including the reads of
the reference ledger.

## 4. Naming the frame

The frame is the first frame, in frame order, whose `state_hash` in the faulty ledger differs from the reference ledger's
`state_hash` for the same frame. A frame the reference ledger does not hold counts as a difference. If no frame differs,
the procedure names no frame and no system.

## 5. Naming the system

In the named frame, the system is the first system, in the order the faulty frame lists its systems, whose `digest` differs
from the reference frame's `digest` for the same system id. A system id the reference frame does not list counts as
differing. If no listed system differs, the procedure names no system. It does not fall back to any component, bit or
write set.

## 6. Scoring

A fault is correct when the procedure names its frame and its system, both from the ground truth of the fault table in
section 7: the frame is `frame` and the system is the one `fault_system` gives for its kind. The score is the number of
correct faults out of 20. The pass mark is 18.

The score also records the maximum number of query calls any one fault took, which must be at most five.

The score is deterministic: the same code on the same table gives the same per-fault result. The final score is run twice,
and both runs must give identical per-fault results.

## 7. Fault table

The table is `fault_table()` in `crates/scene/fault_model.blood`, 20 faults, fixed as of the commit that adds this record.
Ground truth: a velocity fault is written by the kick system, a position fault by the motion system.

| Id | Kind | Frame | Ground-truth system |
|----|------|-------|---------------------|
| 1 | KickVelocityOffset | 3 | kick |
| 2 | KickVelocityOffset | 47 | kick |
| 3 | KickVelocityOffset | 120 | kick |
| 4 | KickVelocityOffset | 199 | kick |
| 5 | KickVelocityOffset | 260 | kick |
| 6 | KickVelocityOffset | 333 | kick |
| 7 | KickVelocityOffset | 401 | kick |
| 8 | KickVelocityOffset | 477 | kick |
| 9 | KickVelocityOffset | 540 | kick |
| 10 | KickVelocityOffset | 588 | kick |
| 11 | MotionPositionOffset | 12 | motion |
| 12 | MotionPositionOffset | 88 | motion |
| 13 | MotionPositionOffset | 175 | motion |
| 14 | MotionPositionOffset | 250 | motion |
| 15 | MotionPositionOffset | 310 | motion |
| 16 | MotionPositionPastBound | 150 | motion |
| 17 | MotionPositionPastBound | 420 | motion |
| 18 | MotionPositionStuck | 230 | motion |
| 19 | MotionPositionStuck | 365 | motion |
| 20 | MotionPositionStuck | 505 | motion |

The table is not changed to suit the procedure. A change to the table, or to the procedure, after the score is taken needs a
new record, and the earlier score stays in the history.

## 8. Relation to the earlier procedure

`localise_by_state` in `crates/scene/fault_query.blood` is the TASK-023 procedure. It names the writer of Position from the
write sets and scores 10 of 20. It is kept as a comparison, is not the scored procedure, and its test pins the 10.

## 9. Result

Taken on commit `c505ff0` (the query as fixed in section 5 of this record), with `blood test crates/scene` run twice, the
verdict cache bypassed (`BLOOD_NO_VERDICT_CACHE=1`).

- **Score: 20 of 20** (pass mark 18). Correct answers: 20. Missed: none. Maximum query calls per fault: 3 (limit 5).
- **Run twice:** both runs passed the test `the per-system digest query names 20 of the 20 faults, with at most five query
  calls each`, which asserts `correct == 20`, `missed` empty and `max_calls <= 5`. The results are identical.
- **Per-fault table:** every fault is correct with 3 calls. The test asserts the count and that no fault is missed, so each
  row below is correct by that assertion. The per-fault frame and system are those in section 7.

| Id | Frame | System named | Correct | Calls |
|----|-------|--------------|---------|-------|
| 1 | 3 | kick | yes | 3 |
| 2 | 47 | kick | yes | 3 |
| 3 | 120 | kick | yes | 3 |
| 4 | 199 | kick | yes | 3 |
| 5 | 260 | kick | yes | 3 |
| 6 | 333 | kick | yes | 3 |
| 7 | 401 | kick | yes | 3 |
| 8 | 477 | kick | yes | 3 |
| 9 | 540 | kick | yes | 3 |
| 10 | 588 | kick | yes | 3 |
| 11 | 12 | motion | yes | 3 |
| 12 | 88 | motion | yes | 3 |
| 13 | 175 | motion | yes | 3 |
| 14 | 250 | motion | yes | 3 |
| 15 | 310 | motion | yes | 3 |
| 16 | 150 | motion | yes | 3 |
| 17 | 420 | motion | yes | 3 |
| 18 | 230 | motion | yes | 3 |
| 19 | 365 | motion | yes | 3 |
| 20 | 505 | motion | yes | 3 |

- **Change from the pre-record code:** the fallback to the Position writer was removed (section 5), and the range bound
  changed from `FRAMES` to `std.u64.MAX` (section 2). Neither changed the answer on this table. The comparison procedure
  `localise_by_state` is unchanged and still scores 10 of 20, and its test still pins that.
