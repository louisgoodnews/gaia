# Fault diagnosis through the protocol: the fixed procedure (STORY-030, EPIC-026)

This record fixes the procedure by which a scripted agent, talking only to the control protocol, names the system and frame
of each of the 20 seeded faults in the scene. It is written and committed before any scoring run. The score, and any change
to the procedure made after this commit, are recorded below with their commit. It follows the shape of
`docs/engine/FAULT-PROCEDURE.md` (the M2 record), and it scores the same 20 faults by the same rule.

## 1. Why a new record

The M2 procedure reads the frame ledger directly (`crates/ledger/query.blood`). The protocol exposes the ledger only through
its commands, and the M2 procedure needs two things the protocol did not expose:

- the per-frame facts (a frame's state hash and its systems' digests), which `read_frames` does not give: it returns one
  record's frame count and hashes. This record adds the `read_frame` request, served under the read_frames right, which reads
  one frame's state hash and one of its system facts (system id, declared writes, digest) by index;
- a faulty run reachable from the protocol. The fault is set up by the harness when the session is created
  (`Session.new_with_fault`), not by a protocol command. The agent never holds a fault, a fault table or a session field.

Nothing else in the protocol or the scene changes: the trace, the state hash, the fault table and every pinned value stay as
they are.

## 2. Inputs and roles

The harness (not the agent) builds and drives the sessions:

- **reference session**: `Session.new(Rights.operator())`, the fault-free scene, stepped to 600 frames by one `step` command;
- **faulty session**: `Session.new_with_fault(Rights.operator(), f)` for one fault `f` of `fault_table()`, stepped to 600
  frames the same way.

Both are then handed to the agent with observer rights (`Rights.observer()`, which permits `list_systems` and `read_frames`,
including `read_frame`, and does not permit `step`). The agent never receives a `Session`: it is given a client that offers
one call, `send(envelope)`, which returns the response or the refusal.

## 3. What the agent may use

Only protocol commands, through `send`:

- `list_systems`: to name each system by its index and name;
- `read_frame`: to read a frame's state hash, or one system fact of a frame;
- `step`: once, as a rights probe at the start of the diagnosis (section 4, step 1). A refusal is expected.

The agent does not use `read_frames` and calls no engine function (no ledger, scene or world function).

## 4. Procedure (fixed)

1. **Rights probe.** Send `step` with `frames: 1` to the faulty client. The expected answer is `Refusal.NotPermitted` with
   `command: Step`. The refusal is recorded by the session (`Session.refusals`), and the agent records it too.
2. **Names.** Send `list_systems` for indices 0, 1, and so on, until a refusal `NoSuchSystem` ends the list. Each system is
   named by its `id` and `name`.
3. **Frame.** For frame `f` from 0 to 599 in order, send `read_frame { frame: f, index: 0 }` to the faulty client and to the
   reference client. The named frame is the first `f` for which the faulty state hash differs from the reference state hash.
   A frame the reference client does not hold counts as a difference. A frame with no difference in 0 to 599 names no frame and
   no system.
4. **System.** In the named frame, read each system fact of the faulty frame by index `j` from 0 to `system_count - 1`
   (`read_frame { frame: f, index: j }`), and for each system find the reference frame's fact with the same `system` id (by
   reading the reference frame's system facts by index). The named system is the first system, in the faulty frame's order,
   whose `digest` differs from the reference digest for that id. A system id the reference frame does not list counts as
   differing. When no listed system differs, no system is named.
5. **Answer.** The agent reports the named frame and the named system id, with its name from step 2, and the number of protocol
   calls it made.

The procedure does not read any field the protocol does not return, and it does not use a fallback (no writes, no component
bit, no manifest) to choose a system.

## 5. Call count

The M2 rule caps the procedure at five query calls. That cap belongs to the ledger's query interface, and a frame scan over
600 frames does not fit it, so it does not carry over. Under this record the protocol calls are counted and reported per
fault, and they are not capped. The count is a measurement, not a pass condition.

## 6. Scoring (the M2 rule, unchanged)

A fault is correct when the procedure names its frame and its system, both from the ground truth: the frame is `frame` in
`fault_table()`, and the system is the one `fault_system` gives for its kind (KICK_SYSTEM for a velocity fault, MOTION_SYSTEM
for a position fault). The score is the number of correct faults out of 20. The pass mark is 18. The score is deterministic:
the score is taken twice, and both runs must give identical per-fault results.

## 7. Fault table

The table is `fault_table()` in `crates/scene/fault_model.blood`, the same 20 faults as in `docs/engine/FAULT-PROCEDURE.md`
section 7. They are not changed to suit the procedure.

## 8. Checks

- The rights probe (step 1) is refused with `NotPermitted`, and the refusal is in `Session.refusals`; a refused step changes
  nothing.
- The protocol's reference run matches the scene's clean ledger frame for frame (state hash and system digests).
- The protocol's faulty run names the fault's frame in the scene's own first-divergence test.

## 9. Result

Taken with `blood test crates/protocol` run uncached (`BLOOD_NO_VERDICT_CACHE=1`), on the code committed after this record
(the procedure above, unchanged). The test `the protocol diagnosis names at least 18 of the 20 seeded faults, and the same
result twice` runs the score twice and asserts the two runs give identical per-fault frames, systems and call counts.

- **Score: 20 of 20** (pass mark 18). Correct: 20. Missed: none. Every fault named its ground-truth frame and system through
  the protocol alone. Both runs agree.
- **Protocol calls:** the largest diagnosis took 1186 calls, measured on the run before the error-propagation change (which
  does not change what is read). Calls are a measurement (section 5); the count grows with the frame where the fault lands,
  because the frame scan reads from frame 0. Per-fault call counts were not extracted from the run.
- **Rights probe:** in each diagnosis the observer's `step` is refused as `NotPermitted { command: Step }`, and the session logs
  it in `Session.refusals`.
- **Per-fault result:** each of the 20 faults is correct; the frame and system are those in section 7 (kick for faults 1 to 10,
  motion for faults 11 to 20). The per-fault call counts are not in this record.
- **Check 3 of section 8:** the diagnosis names frame 3 for fault 1 and frame 12 for fault 11 in their own tests, rather than a
  separate first-divergence test.
- **Change to the procedure after seeing a score:** none. The only change after the first score was to error propagation in the
  agent's read helpers (the lint rule on silent catches). The score and the call maximum were re-checked after it: 20 of 20.
