# Localising faults in the frame ledger

This note answers GAP-003 and TASK-028: how the frame ledger (`docs/engine/FRAME-LEDGER.md`) can name the system that
caused a fault, for the fault kinds in TASK-023. It compares four options, measures each on the TASK-023 fault set, and
recommends one. It also reports a cost problem that no option solves: the ledger as shipped is already above the 5 percent
frame-time budget on the M2 scene.

The prototypes are on throwaway branches and are not merged (see the end). Only this note is committed to
`task/task-028-ledger-research`.

## Problem

TASK-023 injected 20 faults into the M2 scene: 10 velocity writes by the kick system and 10 position writes by the motion
system. The scripted query (`crates/scene/fault_query.blood`) scored 10 of 20, against a target of 18.

Every velocity fault lands in its own frame and changes the position that frame, because motion reads the velocity the kick
just wrote. The ledger's first differing frame is therefore right in every case. The system is wrong, for two reasons:

- The state hash covers positions only (`positions_hash`), so the first differing value is a position. The query names the
  system that declares a Position write, which is motion.
- The system facts are declared write sets (`VELOCITY_BIT` for kick, `POSITION_BIT` for motion). They are the same in clean
  and faulty runs, so the ledger never records anything that differs between the two systems.

The question is what the ledger must carry so that the query can tell the two systems apart, at an acceptable cost.

## Method

- **Fault set and query.** The 20 faults of `fault_table()` are unchanged. The procedure is `localise` in
  `crates/scene/fault_query.blood`: two range reads, then one frame read, so three query calls. A fault is correct when the
  answer names the fault's frame and its system. Where an option needs the query to read new information, the TASK-023
  procedure (`localise_by_state`) is kept and scored on the same ledger, so both scores are shown.
- **Volume.** Bytes per frame follow the record layout in `FRAME-LEDGER.md`. The M2 scene records two system facts a frame,
  not one, so the scene's own volume is larger than the 69.3 bytes in that note (see the cost section).
- **Time.** `crates/scene/ledger_bench.blood` runs 600 frames (one scene run) in three forms: the loop alone, the loop with
  the full ledger, and the systems alone with no trace hash. Each option is benchmarked on its own branch. The branches were
  run in a sweep that alternated them, four rounds each, with `blood bench --samples 9`, as in the TASK-026 measurements.
- **Noise.** Across the four rounds, the loop alone ranged from about 115 to 121 ms per run (about 3 percent), with one
  outlier at about 200 ms. Differences under about 5 ms per run (about 8 µs a frame) are within that noise and are not
  reported as costs.

## The options

### A. A velocity hash in the frame (branch `proto/task-028-a-velocity-digest`, commit `91cc153`)

The frame gets a second 32-byte BLAKE3 hash over the raw velocities, `velocity_hash`, next to `state_hash`. The query finds
the first differing frame from `state_hash`, as before. In that frame it compares `velocity_hash` with the reference. If they
differ, it names the writer of Velocity (kick), because velocity is upstream of position: motion reads Velocity and writes
Position. Otherwise it names the writer of Position.

- Score: **20 of 20** with the adjusted query, 3 calls at most. With the TASK-023 query, 10 of 20, because the state hash
  still covers positions only.
- Bytes: 32 more per frame, so **119.3 bytes a frame** stored for the two-system scene (87.3 now).
- Time: a second full-array BLAKE3 each frame. Extra over the current ledger: **81 µs a frame**.
- Risks: it doubles the hashing cost, which is already the main cost (see the cost section). It only localises when the
  velocity change is visible in the velocity hash, and its rule (velocity is the root) holds because the manifests say motion
  reads Velocity and writes only Position. A combined hash over positions and velocities, which was also
  considered, cannot localise at all: a differing hash names no component, so the score stays 10 of 20.

### B. Observed writes per system (branch `proto/task-028-b-observed-writes`, commit `abe98db`)

Each system records the writes it made in the frame, taken from the world's write path rather than from its manifest. The
world counts successful velocity and position writes, and the loop records the change in those counts across each step. The
system facts keep their 8-byte field, which now holds the count, so the format does not change. The query names the first
system, in step order, whose count differs from the reference, and falls back to the Position writer when none does.

Two variants were measured:

- **B-count** (the count, committed): **20 of 20**, 3 calls at most. Bytes unchanged: **87.3 bytes a frame**.
- **B-bitset** (the bit set of components with any write in the frame, run as an uncommitted edit and then reverted):
  **17 of 20**. Kick faults land in a non-kick frame for 7 of the 10, and then the bit differs. Kick faults in a kick frame
  (frames 120, 260, 540) leave the bit set in both runs. Motion faults always set the same bit, so they rely on the
  fallback. The count is needed; a bit is not enough.
- Score with the TASK-023 query: not defined on the count format, because its bit test finds no Position writer. Its
  answers would be the same as before (motion in every frame, so 10 of 20 by reasoning), but that was not run.

- Time: the counters and the count reads cost within noise (about 5 µs a frame, not distinguishable from zero).
- Risks: a count sees extra or missing writes, not a value. The fault model injects each fault after the system has
  written, so every injected fault adds a write and changes the count. A fault that replaces a write with a wrong value and
  leaves the count the same would not be localised by this option. That case is not in the fault set and was not run, so
  the 20 of 20 depends on how the faults are injected. The counters are also a change to the world's write path, which
  every system uses.

### C. A per-system digest of the values written (branch `proto/task-028-c-system-digest`, commit `c9ab22d`)

Each system's record carries a 64-bit digest of the values it wrote in the frame. The digest is folded at the world's write
path (FNV-style multiply and xor over the entity index and the raw value) and taken and reset once per system per frame.
The query names the first system, in step order, whose digest differs from the reference, and falls back to the Position
writer. The state hash is unchanged.

- Score: **20 of 20** with the adjusted query, 3 calls at most. With the TASK-023 query, 10 of 20 (checked).
- Bytes: 8 more per system per frame, so **103.3 bytes a frame** stored for the two-system scene (87.3 now). The record
  layout was checked by a probe: the covered bytes of the first record are 6168, which the arithmetic gives.
- Time: folding one value per write in the write path. Extra over the current ledger: **1.1 µs a frame**, within noise.
- Risks: a 64-bit non-cryptographic digest. It is not an integrity check; the record's BLAKE3 hash still is. The first-system
  rule assumes the ledger records systems in step order, and that an upstream system runs before the system it feeds. The
  digest is of values, so a value that is written and then rewritten within one window is seen only as its final value.
  Motion's digest covers the same values as the state hash, so the two are partly redundant.

### D. A combination

Not prototyped. B-count and C both reach 20 of 20 with three calls, so a combination is not needed to meet the fault set.
C is preferred to B-count for the reason in the risks of B (values, not counts).

## Results

| Option | Score with adjusted query (of 20) | Score with TASK-023 query | Query calls (max) | Stored bytes a frame, 2-system scene | Extra time over current ledger, per frame |
|---|---|---|---|---|---|
| Current ledger (baseline) | 10 | 10 | 3 | 87.3 | — |
| A: velocity hash | **20** | 10 | 3 | 119.3 | +81 µs |
| B-count: observed write counts | **20** | not defined | 3 | 87.3 | within noise (≤ 5 µs) |
| B-bitset: observed write bits | 17 | not defined | 3 | 87.3 | within noise |
| C: per-system value digest | **20** | 10 | 3 | 103.3 | within noise (≈ 1 µs) |

Time shares, against the loop frame with its trace hash (117 ms a 600-frame run, about 195 µs a frame) and the 5 percent
budget. These are the figures as TASK-028 recorded them. The current ledger's figure was not reproduced; see the
reproduction section below, which gives the measured cost:

| Configuration | Ledger time per frame | Share of loop frame | Against 5 percent |
|---|---|---|---|
| Current ledger | 83 µs (not reproduced; measured median 131 µs) | 43 percent (measured 45 percent) | over |
| A | 164 µs | 84 percent | over |
| B-count | 88 µs | 45 percent | over |
| C | 84 µs | 43 percent | over |

The systems alone, with no trace hash, take about 6 µs a frame. Against that figure the current ledger is about 13 times the
frame. Both ratios are TASK-028's; on the measured cost (131 µs) the ratio is about 22 times. The budget in the vision is a share of frame time, and which frame time is the right base is part of the open
question below.

## Cost of the current ledger

The measurements show that the ledger's cost is not the bytes. It is the positions hash, which re-hashes all 4096 positions
with BLAKE3 every frame (about 82 µs a frame when timed alone on this container, in the pure Blood implementation, STORY-021),
plus the copy that builds the array. The loop's own trace hash (`hash_world`, over positions and velocities) costs about
190 µs a frame, so the loop is already dominated by hashing. FRAME-LEDGER.md says nothing has benchmarked the ledger's time;
it now has, and it is over budget before any option is added.

### Reproduction of the 83 microsecond figure (STORY-021)

**Status: not reproduced.** The current ledger's measured cost is a median of 131 µs a frame, and 83 µs lies below the
interquartile range of the measurements.

Method: one container, the fault-free M2 scene (4096 entities, 600 frames), 11 rounds. In each round every variant ran once,
`blood bench --samples 9` per invocation, with the order rotated between rounds. The probe is a scratch copy of the branch's
`HEAD` with one extra file (`crates/scene/probe_split.blood`); nothing was committed from it. Per frame, in microseconds:

| Variant | Median | Interquartile range | Min to max |
|---|---|---|---|
| Loop alone (step with its trace hash) | 291 | 282 to 370 | 274 to 380 |
| Loop plus positions copy and hash, no append | 408 | 400 to 459 | 393 to 533 |
| Full ledger (`run_with_ledger`) | 433 | 408 to 525 | 398 to 529 |
| Positions hash alone (fixed world, no loop) | 82 | 82 to 85 | 80 to 129 |
| BLAKE3-256 on a fixed 65 552-byte buffer (one call) | 158 | 154 to 164 | 153 to 267 |

Paired within each round (the variant minus the loop in the same round):

| Difference | Median | Interquartile range | Min to max |
|---|---|---|---|
| Positions copy and hash | 119 | 43 to 170 | 20 to 242 |
| **Full ledger (the ledger cost)** | **131** | **115 to 152** | **32 to 247** |
| Full ledger minus positions hash | 22 | | −114 to 125 |

**The ledger cost the budget decision relies on: 131 µs a frame** (median of 11 paired rounds; interquartile range 115 to
152; min 32, max 247). That is 45 percent of the loop frame on this container (291 µs), and about 0.8 percent of a 60 Hz
frame (16.7 ms).

Explanation of the difference. The 83 µs figure matches the GAP-010 measurement in `docs/engine/RECOMMENDATIONS-MEASURE.md`,
which TASK-028 quotes (loop 116.9 ms a run, ledger 167.1 ms a run, difference 83.6 µs). Its difference was taken between
two separate invocations. The 210 µs figure in GAP-021 used the same method (loop 115.8 ms, ledger 242.7 ms, difference
211 µs). So the two figures differ in their ledger invocations, not their loop invocations, which agree to 1 ms:

- **Scope (hash only or whole ledger): not the cause.** Both figures measure the whole ledger minus the loop. The whole
  ledger adds only about 22 µs over the positions hash (paired median), so scope alone cannot make a factor of about 1.6.
- **Host speed: not supported.** The loop alone is 291 µs here, against about 195 µs in TASK-028. But the BLAKE3 throughput
  on the fixed buffer is steady here (158 µs in 10 of 11 rounds), and the positions hash alone (82 µs) equals TASK-028's
  83 µs. A host 1.5 times slower would have lengthened the hash too.
- **Scene size and frame count: not the cause.** All three records use 4096 entities and 600 frames. This was not varied.
- **Run state of the ledger invocation: the cause, most likely.** The two ledger invocations differ by 75 ms a run, while
  the loop invocations do not. Within this session the loop invocations range 164 to 228 ms and the ledger invocations
  239 to 317 ms, so an unpaired difference of two invocations swings by over 100 µs a frame. Paired within a round, the same
  ledger cost is 32 to 247 µs. 210 µs is therefore a possible single round, but not the median; GAP-024's earlier
  statement that it lay above every paired round is no longer true with 11 rounds.

The 83 µs figure is not explained as a measurement of the hash alone. TASK-028's raw output is not in the repository, so
whether it timed the hash alone cannot be checked, and it is not claimed.

## Recommendation

Choose **C, the per-system digest of the values each system wrote**, taken at the write path.

Why:

- It reaches 20 of 20 with three calls, and it still does so if a fault replaces a value rather than adding a write, which
  B-count cannot guarantee. That case is argued from the design and was not run.
- It costs 16 bytes a frame for the two-system scene, about 18 percent more than the current ledger, and no measurable time.
- A costs the most time, about 81 µs a frame more, because it re-hashes the velocities in full.
- B-count is free in bytes but relies on the counts carrying the information; B-bitset shows that a bit is not enough, and
  the count is a weaker observation than the values.

C changes the ledger format (an 8-byte field in each system fact, and FORMAT_VERSION must move). It adds a write-path
digest, which touches the world's set operations. These are the two things the user should accept.

## ADRs the user must accept

1. **ADR: the ledger records a per-system digest of the values each system wrote.** Each system fact gains a 64-bit digest
   taken at the write path; `FORMAT_VERSION` becomes 2; the localisation query names the first system in step order whose
   digest differs from the reference, with the Position writer as fallback. It changes the record layout (+8 bytes a system
   a frame) and the world's write path. It does not change the state hash.
2. **ADR: the frame-time budget for the ledger.** The current ledger, and every option, exceed the 5 percent budget on this
   scene, because the ledger re-hashes the full position array each frame. The user must decide one of: (a) accept that the
   ledger is over budget while on, and record the measured share; (b) make the state hash incremental, so that it folds the
   per-system digests of ADR 1 instead of re-hashing the arrays (this could remove most of the cost, but it was not measured
   and it would change the state hash); or (c) sample the ledger, which the vision allows as a trade-off. This note does not
   choose among them.

## What is not known

- Whether a value-replacing fault is localised by C and not by B-count. Argued from the design; not run. Adding such a
  fault to the set would need the user's approval, because the fault set is fixed for TASK-023.
- The score with the TASK-023 query on the B-count format. It is not defined, so it was not run.
- Whether the incremental state hash in ADR 2(b) keeps the trace and ledger hashes consistent, and what it costs. Not
  prototyped.
- The cost is for this Blood build on this container, in a single-threaded scene. The BLAKE3 figure is the pure Blood
  implementation. A SIMD or native hash would change the ledger's share, and the comparison between options would not
  change much, because they all add hashing or counting of the same kind.
- Disk, network and output cost of the ledger were not measured; the ledger is still in memory.
- The 5 percent budget is stated against frame time. The measured shares are against the loop with its trace hash (the
  form the loop runs now) and against the systems alone (about 6 µs). Which base is right is part of ADR 2.
- The benchmark runs the ledger's work in the bench harness. Option B's counters and option C's digests are in the
  prototype's write path, so their cost is measured in the prototype's loop. The record encoding for the extra bytes is not
  timed separately; its cost is small next to the hashing.
- Noise: the loop alone varies by about 3 percent across rounds. Option A's +81 µs a frame is far outside that noise.
  Options B-count and C differ from the current ledger by less than the noise, so their time cost is stated as an upper
  bound of about 5 µs a frame.

## Prototype branches

All throwaway, not merged, not pushed:

- `proto/task-028-a-velocity-digest` at `91cc153`: option A.
- `proto/task-028-b-observed-writes` at `abe98db`: option B, count variant. The bitset variant was an uncommitted edit that
  was run and reverted.
- `proto/task-028-c-system-digest` at `c9ab22d`: option C.

Each branch carries `crates/scene/ledger_bench.blood` and a `probe_tests.blood` that reports the score. The ledger tests
were run on A, B and C and pass (the volume test was updated to each layout). The scene test suite was not run on the
branches; it pins the TASK-023 score of 10, so it is expected to fail on them.

## Implementation: option C in format version 2 (STORY-022)

Option C is implemented on `task/story-022-system-digest`, with `FORMAT_VERSION` 2. The prototype's per-component
digests with a fixed pairing are not used: GAP-025 showed they misattribute when two systems write one component.

- **The digest is per system.** The world folds each write (component tag, entity index, raw value) into an open digest.
  Each system closes it at the end of its own step with `World.close_system`, and the ledger reads the closed digests
  once per frame with `World.take_digests`. In the fault harness the kick system closes after its step (and after any
  injected kick fault), and the motion system closes after its own. The layout is in `FRAME-LEDGER.md`.
- **The query** names the first system in step order whose own digest differs from the clean run's digest for that
  system. It falls back to the Position writer when no digest differs. It makes three query calls.
- **Score: 20 of 20** on the TASK-023 fault set, with the scene's own ledger (`score_table`, pinned by
  `fault_tests.blood`: "the per-system digest query names 20 of the 20 faults"). Kick faults are named to the kick system,
  and motion faults to the motion system. The TASK-023 state-only procedure (`localise_by_state`) still scores 10 of 20,
  pinned by a test, so both results are on record.
- **Two writers on one component** (`crates/scene/two_writer.blood`, `two_writer_tests.blood`): two systems write
  Velocity and a third writes Position. Four tests pass. A fault by the first writer is named to the first writer; a
  fault by the second writer is named to the second, and the first writer's digest is unchanged in that frame; a fault
  by the first writer changes only the first writer's digest where the second writer wrote nothing.
- **Bytes:** 103.3 bytes a frame for the two-system scene (87.3 before), from the layout. The ledger volume test
  measures the one-system batch at 4608 covered bytes, 77.3 bytes a frame with the stored hash.
- **Time: not measured in STORY-022.** The budget question is GAP-021's, and the ledger's time was measured only on the
  prototype (option C at about 210 µs a frame, paired, against the loop's 193 µs). That figure has not been re-measured
  on this layout.
- **Limits.** The engine does not own the system boundaries. The loop still runs every system inside one closure, so a
  scene must close each system's digest itself, as the fault harness and the two-writer scene do. A scene that never
  takes its digests keeps them in the world's list. The state hash and the trace hash are unchanged.


## STORY-024: paired v2 ledger and canonical step-hash reuse (2027-01-01)

Owner-confirmed budget: 5% of the full 1/60 s frame, **833.33 μs**. The loop-relative share is a
diagnostic only. The benchmark includes world setup, the 600-frame deterministic script, complete
loop trace hashes, and (where enabled) system digests, ledger encoding and appends/sealing;
setup is amortised over 600 frames. The 16,384-entity fixture uses the same fixed pattern and
the same input targets as the 4,096-entity fixture.

Measured in three rotated interleaved rounds, five release samples per invocation, 600 frames
per iteration, Blood 0.0.24 (-O3), Linux x86_64, AMD EPYC 9V74, 9 logical CPUs visible to
the container, 4 build jobs and 2 Blood threads. This is a shared container, not pinned
reference hardware. [Raw output](measurements/ledger-v2-2027-01-01.txt). Reproduce under the
build lock with `python3 scripts/bench/ledger_rounds.py --rounds 3 --samples 5`.

| Entities | Mode | Median μs/frame | Round median range | Observed per-round p95 range |
|---:|---|---:|---:|---:|
| 4,096 | loop | 306.3 | 300.4–316.2 | 325.1–427.1 |
| 4,096 | v2 positions hash | 449.7 | 367.9–488.6 | 428.8–1101.7 |
| 4,096 | step-hash reuse | 290.2 | 289.9–294.2 | 358.8–425.0 |
| 16,384 | loop | 1138.7 | 934.9–1150.3 | 1090.9–1342.4 |
| 16,384 | v2 positions hash | 1793.0 | 1653.7–1883.8 | 2133.5–2418.5 |
| 16,384 | step-hash reuse | 1249.5 | 1041.8–1376.6 | 1410.8–1466.5 |

The budget comparison uses paired medians within each round (ledger minus loop), not a
difference of overall medians. Negative estimates mean baseline/measurement noise, not
negative physical cost.

| Entities | Ledger mode | Median paired overhead μs | Range μs | Full-frame share | Loop-relative share | Budget |
|---:|---|---:|---:|---:|---:|---|
| 4,096 | positions hash | 149.3 | 61.6–172.5 | 0.90% | 49.70% | all rounds pass |
| 4,096 | reuse | −16.1 | −26.2 to −6.2 | −0.10% (noise) | −5.25% (noise) | all rounds pass |
| 16,384 | positions hash | 745.1 | 503.5–858.1 | 4.47% | 65.43% | median passes, one round fails |
| 16,384 | reuse | 110.8 | −108.5 to 441.7 | 0.66% | 9.73% | all rounds pass |

The 16,384-entity result supports adopting canonical step-hash reuse; its worst observed
paired round leaves 391.7 μs headroom. It is not a guarantee of reference hardware timing,
or of individual frame p95. For comparison, GAP-024's earlier positions-hash median at
4,096 was 132 μs (eleven rounds, different run); this run's 149.3 μs is within the same order,
but three noisy rounds cannot isolate the new digest cost from host speed. The baseline
loop also includes setter digest folding, so this is the incremental ledger cost as
implemented, not a pure digest-on/off experiment. Separate buffer reuse and dirty-chunk
density experiments remain open. No result here establishes renderer-inclusive cost.

The reuse regression compares every trace hash and each system digest across both modes,
and checks the reused ledger state hash against each canonical step hash. Existing
20-fault and two-writer evidence must still pass the full gate before merge.
