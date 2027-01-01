# Recommendations from the gap measurements

Status: research record for six open gaps. It proposes decisions; it does not make them. The gap files and
milestone files are updated from this document by the planning process, and nothing here is a planning item.

Gaps covered: GAP-008 (fault criterion), GAP-009 (`hash_world` allocation), GAP-010 (ledger frame-time share),
GAP-014 (chunk size), GAP-015 (context cost), GAP-020 (remaining fixed-point gap).

## Method and machine

- Machine: one shared cloud container, Intel Xeon @ 2.10 GHz, 4 vCPUs, 16 GiB RAM, Linux 6.18. Not pinned, not
  frequency-locked, and not a reference machine. Numbers are comparable within this session only.
- Toolchain: Blood 0.0.24 (store vintage `e480e909`). `blood bench` compiles at `-O3` (the harness prints it);
  `blood build --release` was used for the machine-code checks.
- Timing: each variant is one `blood bench FILE -k NAME --samples 30` invocation, which prints a median and a p95 per
  iteration. Variants are alternated: in each round every variant runs once, in a fixed order, and the rounds repeat.
  Five rounds, except where the text says three. Per variant, the reported figure is the median of the per-round
  medians, and the spread is the min to max of those. A difference is "inside the noise" when the spreads overlap.
  The alternation driver is a short Python script kept outside the repository; it parses the `median ns/iter` column.
- Probes, alternative hash variants and probe tests are on the local branch `probe/gaps-measure` (commit `a994dad`).
  They are not for merge and are not pushed. Only this document is committed on `task/gaps-measure`.
- Allocation counts come from the cumulative counter `std.perf.heap_allocs()`, read as deltas.
- Commands quoted below are relative to the worktree root, on the probe branch.

---

## GAP-008: does the fault criterion need an LLM agent, or is a scripted procedure enough?

**Question.** MS-002 exit criterion 3 reads "An agent names the correct system and frame in at least 18 of 20
injected faults". Does "agent" require an LLM, or does a scripted procedure meet it?

**Recommendation.** Read criterion 3 as a fixed scripted query procedure that sees only the ledger's query
interface, keep the LLM reading as a separate measured criterion in M8, and count neither until GAP-003 is decided,
because on the current ledger no honest procedure can name the velocity faults.

**What each reading means.** The scripted reading tests whether the ledger carries the information: it is
deterministic and runs in the gate. The LLM reading tests whether an agent can use the query interface: it is
stochastic, needs several runs, and cannot run in the gate. Vision 6.9's "an agent with only the ledger" names the
intended consumer, and M8's own risk note already says criterion 3 stays scripted "until an LLM is measured".

**Evidence.**

- `crates/scene/fault_query.blood` is the procedure. It makes two range reads and one frame read (three calls, at most).
  It names the system that declares a Position write in the first differing frame.
- `crates/scene/fault_score.blood` and `crates/scene/fault_tests.blood` give the score: 10 of 20, with at most 3 calls.
  The test pins 10.
- The probe `crates/scene/probe_missed.blood` (probe branch) shows the ten misses are exactly the velocity faults,
  ids 1 to 10. The ten hits are the position faults, ids 11 to 20.
- Why the velocity faults cannot be named from this ledger. A velocity fault at frame f changes the kick system's
  output, and the motion system then moves every entity differently from frame f on. A position fault at frame f
  changes positions directly from frame f on. Both produce the same sequence of differing state hashes, because the
  ledger hashes positions only (`positions_hash`). The system facts are identical in the clean and faulty runs
  (`crates/scene/fault_ledger.blood` records zero cost and the same write sets). So the ledger gives the same answer
  for the two kinds of fault at a given frame, and a rule that scores above 10 would have to key on the frame number
  of the answer key. That would not be a procedure.
- Consequence: an LLM given the same ledger has the same information, so its ceiling is also 10 of 20. Measuring an LLM
  now would measure the ledger, not the agent.

**Proposed wording for MS-002 criterion 3** (not applied; the milestone file is unchanged):

> - [ ] A fixed scripted query procedure, which sees only the frame ledger's query interface and makes at most five
>   calls per fault, names the correct system and frame in at least 18 of the 20 injected faults. The procedure and
>   the fault table are fixed before the score is taken.

**Proposed addition to MS-008** (after GAP-003 is decided, and not before):

> - [ ] A language-model agent, given only the protocol and the same 20 faults, names the correct system and frame in at
>   least 18 of 20 in each of three runs, and the spread of the three is reported.

**Could not measure.** No LLM run was made. The measurement needs a model, a fixed prompt and the protocol, and it is
not in this task. The ceiling of 10 is derived from the ledger's content, and I did not prove it for all possible
procedures; I showed it for the two readings that exist.

**Risks.**
- If criterion 3 is kept as "an agent" without wording, M2 can be closed by an LLM run that was never specified, or
  it stays open forever.
- A scripted procedure tuned to the table would pass criterion 3 and show nothing. The fixed-before-scoring wording
  guards against that, but only if the procedure is reviewed.
- Until GAP-003 is decided, both readings fail in the same way. Changing the wording does not close M2.

**Follow-up work implied.**
- Decide GAP-003 first: either a velocity digest in the state hash, or the observed writes per system in the ledger.
- Apply the proposed criterion 3 wording to MS-002 through a decision record, since it changes a milestone criterion.
- Add the LLM criterion to MS-008 after the fault table and protocol exist, with the run count and spread stated.
- Fix the procedure's rule in a written record before the next score is taken.

---

## GAP-009: `hash_world` allocates a buffer on every step

**Question.** Does the per-step allocation in `crates/phoebe/hash.blood` cost time, and can the hash be computed
without allocating while giving the same bytes?

**Recommendation.** Keep one byte buffer for the loop (cleared each step, not rebuilt) and write the eight-byte
values with the standard `push_u64_le`. This removes all per-step allocation and saves about 16 percent of the hash
time. The hash bytes stay identical, which was checked on every frame of the M2 scene.

**Measurements** (`blood bench crates/phoebe/probe_hash.blood -k NAME --samples 30`; five alternating rounds,
median of run medians, ns per call, spread in brackets; one hash call is one step's hash):

| Variant | median | spread |
|---|---|---|
| `bench_hash_alloc`: committed `hash_world` (allocates, `push_u64`) | 192 025 | 188 229 to 194 035 |
| `bench_hash_reuse`: reused buffer, `push_u64` | 189 320 | 186 224 to 191 581 |
| `bench_hash_alloc_le`: allocates, `push_u64_le` | 161 554 | 158 742 to 164 919 |
| `bench_hash_reuse_le`: reused buffer, `push_u64_le` | 162 010 | 160 160 to 162 527 |

- Allocation: 12 heap allocations per call of the committed `hash_world` (growth of the buffer from empty to 65 552
  bytes), and 0 per call with a reused buffer (probe test `probe allocs`, counter deltas).
- The allocation itself is inside the noise: the reused buffer is 1.4 percent faster, and the ranges overlap.
- `push_u64` against `push_u64_le` is outside the noise: about 30 µs of the 192 µs is the byte-at-a-time loop in the
  committed `push_u64`.
- Breakdown, one session, three alternating rounds (ns per call; commands `-k bench_build_only_le`, `-k bench_blake_only`,
  `-k bench_compress_1025`): buffer build with `push_u64_le` 5 639 (5 588 to
  5 813); BLAKE3 over the 65 552-byte buffer 155 910 (153 645 to 279 584, one high run); BLAKE3 compression alone over
  the same 1 025 blocks 103 478 (101 672 to 175 007). The gather of message words and the tree come to about 50 µs of
  the BLAKE3 figure (the difference, not measured separately).
- Equality: `crates/scene/hash_equiv_tests.blood` (probe branch) steps the M2 scene 600 frames with the committed
  step, and at each frame asserts that `hash_world_into` and `hash_world_into_le` give the committed hash. It passes.
- Zero-allocation budget: `crates/scene/probe_budget.blood` (probe branch) runs `advance` and the reused-buffer hash
  under `@budget(max_heap_allocs: 0)` with a kick input present. It passes.
- Full run: `run_scene` performs 7 817 heap allocations per run (counter delta). Of these, 7 200 are the hash
  (600 frames × 12). 605 come from `scripted_inputs()`, one vector per frame. The rest, about 12, come from world
  construction and the trace. A full run therefore cannot pass a zero-allocation budget by changing the hash alone.

**What could not be measured.**
- The loop itself was not changed. The zero-allocation check covers `advance` plus the hash, not `step` or `run`,
  because `step` still calls the allocating `hash_world`. The whole-frame time saving is therefore not measured in
  the loop, only in the hash (which is the loop's whole hash cost).
- A zero-allocation `run_scene` needs the input vectors and the trace preallocated by the caller. That is a design
  change, and it was not made.

**Risks.**
- Holding a 64 KiB buffer per loop is a small memory cost, but a loop that is shared between threads needs one buffer
  per thread.
- A buffer reused across steps is correct only if `clear()` resets the length and nothing holds a view of it.
- The byte layout is the contract: any change to the order of values changes every recorded hash and every stored
  trace. The equality test guards the current layout only.

**Follow-up work implied.**
- Change `hash_world` to take a caller-owned buffer and use `push_u64_le`. Keep the allocating wrapper for tests only.
- Add the per-frame equality test (`hash_equiv_tests.blood`) to `crates/scene` as a permanent test.
- Preallocate the trace and the input vectors in `run_scene`, then state the zero-allocation budget for the stepping
  loop rather than for the whole run. Amend the TASK-029 criterion wording to match.
- Separately, the BLAKE3 gather reads one byte at a time through `byte_or_zero`. It is the larger cost (see GAP-010
  and GAP-020) and is a separate task.

**Update (TASK-029, second pass).** The per-frame input vectors are gone: `run_scene` builds one input buffer and one
hash buffer and runs the frames through `run_frames`, so a full run makes 7 heap allocations (was 614 at `main`; 5 before STORY-023 added the digest list and frame order), all in
setup, and the 600-frame loop under `@budget(max_heap_allocs: 0)` passes. The fault-code step callers reuse one hash
buffer. The trace digest of the 600 frames is pinned (`hash_tests.blood`).

---

## GAP-010: the ledger's frame-time share is not measured

**Question.** What is the ledger's time per frame on the M2 scene, against the 5 percent frame-time budget in vision 6.9?

**Recommendation.** Record both readings of "frame", because they give opposite answers: on the M2 scene the ledger
costs about 43 percent of a frame, and on a 60 Hz engine frame (16.7 ms) it costs about 0.5 percent. Decide which frame
the budget is stated on, and say the M2 result is a failure of the budget as written. The cost is one extra BLAKE3
pass over the positions per frame; any fix is the hash (see GAP-009, GAP-020), not the append.

**What the ledger does per frame.** The test model of the loop is `run_with_ledger` in
`crates/scene/fault_ledger.blood`. Per frame it calls `positions_of` (a `Vec<Fixed>` built from the world), then
`positions_hash` (a byte buffer of 32 768 bytes and one BLAKE3 pass), then builds a `FrameFact` and appends it. Every
60 frames it seals a record (one BLAKE3 over 4 128 bytes). The loop's own trace hash (`hash_world`) is a separate
BLAKE3 pass over 65 552 bytes, so a frame with the ledger hashes about 1.5 times as much as a frame without it.

**Measurements** (median of five alternating rounds, spread as min to max; a one-line summary of the commands is
given under each table):

Same shape, 600 frames per iteration, fresh world per iteration (`bench_fresh_600_step` and
`bench_fresh_600_step_ledger` in `crates/scene/probe_ledger.blood`):

| Variant | per iteration | per frame |
|---|---|---|
| Plain loop (step with hash) | 116.9 ms (116.0 to 119.3) | 194.9 µs |
| Plain loop plus ledger work | 167.1 ms (166.4 to 172.2) | 278.5 µs |
| Ledger cost | +50.2 ms | **+83.6 µs, +43 %** |

Persistent world, one frame per iteration (`bench_frame_advance_only`, `bench_frame_step`,
`bench_frame_step_ledger`):

| Variant | per frame |
|---|---|
| Advance only (the two systems, no hash) | 4.03 µs (3.96 to 4.09) |
| Step (systems plus `hash_world`) | 196.6 µs (194.6 to 203.7) |
| Step plus ledger work | 283.7 µs (276.7 to 292.8) |
| Ledger cost | **+87 µs, +44 %** |

Commands: `blood bench crates/scene/probe_ledger.blood -k bench_fresh_600_step --samples 30` (and the `_ledger`
variant, `bench_frame_*` likewise). The ledger's own hash step, `positions_of` plus `positions_hash` alone
(`bench_hash_only`), is 89.3 µs (87.1 to 91.6).
This matches the measured ledger cost, so the `FrameFact` build and the append are inside the noise.

Shares:
- Against the M2 scene frame (195 µs plain): **43 to 44 percent**. The 5 percent budget is not met.
- Against a 60 Hz engine frame (16.67 ms, where 5 percent is 833 µs): **0.50 to 0.52 percent**. Met.

**Discrepancy.** The same 600-frame loop written as a named function (`run_plain`, in the probe file) measured 164 ms per run, and
the same loop written as a bench body measured 117 ms. The difference is about
40 percent and is in code generation, not in the ledger. I did not identify the cause. The comparisons above use
same-shape pairs only. `bench_run_ledger`, which runs the test model `run_with_ledger` as it is written, measured 245 ms per run. That is
consistent with the same-shape figure of 167 ms plus the fault closure, but the closure was not isolated.

**What could not be measured.**
- There is no production ledger path. `run_with_ledger` is a test model in `crates/scene`, so the figures are for the
  test model's loop, not the engine's.
- The ledger's disk and transfer cost. The ledger is in memory (`FRAME-LEDGER.md`, "Limits of this measurement").
- Per-system cost. The ledger's cost fields are zero in the test model, so the per-system budget check is not measured.
- A pinned machine. The figures are good for comparing the two variants on this container only.

**Risks.**
- If the 5 percent budget is read against the scene frame, the ledger as written fails it by a factor of about 8.6 (43 against 5), and
  the M2 risk "the ledger's volume cost may exceed the 5% budget" is already realised (the risk was written about
  volume, and the failure is time).
- Sampling the state hash (one hash per N frames) would cut the cost to about 1/N, but GAP-008 and the vision's success
  test need per-frame localisation. Sampling coarsens the answer to N frames, so it is a decision about the test, not
  only a speed-up.
- Sharing the trace hash with the ledger removes the second pass, but the trace hash covers velocities too, so the
  ledger's state hash would change (and GAP-003 asks for velocity data in the ledger anyway).

**Follow-up work implied.**
- Decide the frame the 5 percent budget is stated on, in a decision record, and amend vision 6.9 to name it.
- Record the measured M2 figure (43 percent on the scene frame) in the M2 risk, so it is not read as met.
- Decide among sharing the hash with the trace, sampling, or a faster BLAKE3 before M6 (rollback records per frame).
- Find why the loop's code generation changes by about 40 percent between the two shapes, since any budget measurement
  depends on it.
- Add a production (non-test) ledger path, so the measurement is of the engine's loop.

---

## GAP-014: what chunk size does content-defined chunking use?

**Question.** What target size and threshold should content-defined chunking use (vision 6.4, open question 5)?

**Recommendation.** Do not choose a number yet. Start the sweep from an average of 64 KiB with a minimum of 16 KiB and a
maximum of 256 KiB, sweep from 4 KiB to 1 MiB on real packs at M4, and decide from the dedup ratio and the index size
together.

**Why there is no measured number.** The repository has no binary assets. I checked the tracked files: there are no
`.gpak`, texture, mesh, audio or font files (the tracked files are Markdown, Blood, Python and manifests). A chunk size
measured on synthetic bytes would say how the chunker behaves on random data, not how it behaves on assets, so I did
not produce one.

**Starting value: reasoning only, not measured.**
- Index size, from arithmetic, assuming a 44-byte index entry (32-byte BLAKE3 name, 8-byte offset, 4-byte length):
  a 1 GiB asset has about 16 384 chunks at 64 KiB average (about 0.7 MiB of index), and about 131 072 chunks at 8 KiB
  (about 5.6 MiB of index). The index is read at load, so the small end costs startup time.
- Dedup granularity against index size: smaller chunks find more shared bytes after an edit, larger chunks cost less
  index. The sweep measures that trade; the arithmetic fixes only the index side.
- Upload: a chunk is the unit of a hot-reload upload (vision 6.4, success test b), so a chunk far below an upload batch
  adds per-chunk overhead.
- Published defaults, for orientation only: as I recall, casync uses an average near 64 KiB, and restic and borg use
  MiB-scale averages. Not checked in this session; verify before citing.
- ADR 0007 aligns chunks to 64 bytes (256 for buffer data). Content-defined cut points do not fall on those boundaries,
  so the chunker must cut on multiples of the alignment or pad. That changes dedup, so it belongs in the sweep.

**What to measure, and with what data.**
- Data: at least two versions of each real asset set, with small edits (one texture changed, one mesh moved), from a
  source whose licence allows storing it in the repository or a test bucket. The user must choose that source; none
  was fetched here.
- Metrics, for each average chunk size in a powers-of-two sweep from 4 KiB to 1 MiB, and each cut-point policy
  (free, or aligned to 64 and to 256 bytes): unique bytes stored across both versions, the number of chunks, index bytes,
  bytes uploaded for the edit, and time to chunk the set.
- Acceptance: the threshold (the size below which an asset is stored whole) is set from the small end of the sweep,
  where chunking stops saving bytes once the index costs more than it saves.

**Could not measure.** Everything, on real data. The repository has none, and the build milestone (M4) is where the
assets first exist.

**Risks.**
- A size chosen now from the reasoning above would be fixed into the format (ADR 0007 names chunks by hash, so a change
  of size changes every name). The decision should be taken on measured data and recorded in an ADR before any pack is
  written.
- Synthetic or single-version data will favour the largest chunks, because they do not test edits.

**Follow-up work implied.**
- At M4, obtain two versions of a real asset set under a licence that permits it, and run the sweep above.
- Write the decision in an ADR that supersedes the open question in vision section 10.
- Decide the alignment policy for cut points, with the ADR 0007 alignment rules in view.

---

## GAP-015: what does the declared-access context cost in a release build?

**Question.** Does passing the Themis capability contexts to the scene's systems cost time once compiled, and does
the default context compile away (vision 6.1, open question 6)?

**Recommendation.** Keep the context design. The contexts cost nothing measurable in the M2 scene: the frame with
contexts and the same frame without them differ by less than the noise, and the optimised entry point contains no call
to any context or system.

**Measurements.** Bench functions in `crates/scene/probe_contexts.blood` (probe branch), run with
`blood bench crates/scene/probe_contexts.blood -k bench_ctx_frame --samples 30` and the other names. The no-context variants are
`apply_kicks_noctx` and `move_entities_noctx`: the same arithmetic and `World` accessors, without the context
parameter. Five alternating rounds, medians, spread as min to max, ns per frame:

| Variant | median | spread |
|---|---|---|
| Full frame with contexts (`advance`) | 4 025 | 3 906 to 6 785 (one high run) |
| Full frame without contexts (`advance_noctx`) | 4 061 | 3 896 to 4 261 |
| Move system with contexts | 4 007 | 3 905 to 4 015 |
| Move system without contexts | 4 001 | 3 931 to 4 061 |

- Full frame: the no-context frame is 0.9 percent faster, and the ranges overlap. Inside the noise.
- Move system: 0.1 percent, inside the noise.
- Equality: `crates/scene/probe_ctx_equiv.blood` (probe branch) runs 600 frames both ways and asserts identical
  state hashes at every frame. It passes.
- Build: `blood bench` compiles at `-O3`. For the machine code I built `crates/scene/probe_entry.blood` with
  `blood build --release --symbols`, which calls both frame functions 1 000 times. The IR (`--emit ir`) shows the
  context parts as zero-size struct types (`%S_c44c... = type {}`). The disassembly of the optimised entry
  (`objdump -d`) contains calls only into the standard runtime (buffer growth and free, overflow and bounds traps). There
  is no call to `kick_context`, `motion_velocity_context`, `motion_position_context`, `apply_kicks`, `move_entities`, or
  the `read_*` and `write_*` functions: they are inlined and erased.

**What could not be measured.**
- Only the default context set (the scene's kick and motion systems) was measured. The replay, rollback and test
  contexts in vision 6.1 are not built, so their cost is unknown.
- The whole engine. The scene is two systems over 4 096 entities. A frame with more systems and access checks may
  cost more, and that has not been measured.
- A different machine. The no-context and context variants were compared on this container only.

**Risks.**
- The absence of cost holds for these two systems. A context that carries state (a recorder, for the replay context)
  would not compile away, and that is where a cost is likely.
- The check is on the optimiser's behaviour, which can change between Blood releases. The disassembly check should
  be kept with the build, not only recorded here.

**Follow-up work implied.**
- Add a release-mode benchmark of the context frame and the no-context frame to `crates/core/scene_bench.blood`, run
  in alternation, and record it in vision 6.1 as the measured cost.
- Build the replay context (it records hashes, so it will show whether state-carrying contexts compile away) and
  measure it against the default context.
- Keep the optimised-entry check (no calls to context functions) as a gate step, so a release change that stops the
  inlining is noticed.

---

## GAP-020: is the remaining fixed-point gap worth more work?

**Question.** After TASK-026, the fixed-point scene step is about 1.4 times the raw `i64` step. Where does the rest
of the time go, and is it worth more work?

**Recommendation.** Do not spend more work on the scene step. The remaining gap is about 1.5 µs of a 197 µs M2 frame
(under 1 percent), because about 80 percent of the frame is the BLAKE3 pass of the state hash. The effort that pays is
the hash (GAP-009 and GAP-010 both point there). The cause of the residual 1.5 µs is not isolated (see below), and the
decision to leave it is recorded here.

**Measurements** (`crates/core/probe_fixed.blood` and `crates/core/scene_bench.blood`; five alternating rounds, except
the placement rows, which are three; ns per frame of 4 096 entities. Commands:
`blood bench crates/core/scene_bench.blood -k bench_scene_fixed --samples 30`, and the `bench_p_*`, `bench_pl_*`,
`bench_rl_*` names in `probe_fixed.blood`):

| Variant | median | spread |
|---|---|---|
| `bench_scene_fixed` (committed: `new_scene` plus `step_scene`) | 5 539 | 5 466 to 5 660 |
| `bench_scene_raw` (committed raw `i64`) | 3 995 | 3 873 to 4 108 |
| Committed scene path, earlier session | 5 458 | 5 404 to 5 597 |
| Fast kernel on local `Vec<Fixed>` (`bench_p_fixed_fast`) | 3 645 | 3 555 to 4 015 |
| Raw kernel on local `Vec<i64>` (`bench_p_raw`) | 3 664 | 3 558 to 3 939 |
| Fast kernel on the scene's own fields (`bench_p_scene_fields_direct`) | 5 528 | 4 981 to 5 809 |
| Fixed kernel, bound check removed (`bench_p_fixed_nobound`) | 3 041 | 2 835 to 3 061 |
| Raw kernel, bound check removed (`bench_p_raw_nobound`) | 2 891 | 2 829 to 3 097 |

Reading the table:
- Committed ratio 5 539 / 3 995 = 1.39. On locals the fast kernel equals the raw kernel (ratio 1.0, inside the noise),
  so the arithmetic and the checked path are not the gap. The bound check costs about the same in both (0.6 and 0.8 µs).
- The gap appears when the vectors are fields of a `Scene`: the same kernel costs 5.5 µs on fields and 3.6 µs on locals.
  Calling the kernel directly on the fields is just as slow, so the fast-flag branch is not the cause.
- Buffer placement. The fixed kernel on locals with a pad allocation before the velocity buffer (`bench_pl_pad0`,
  `pad1`, `pad2`; three rounds) gave medians 3 721, 5 334 and 3 933 ns, with pad1 spanning 3 593 to 6 931. The raw kernel
  under the same pads (`bench_rl_pad*`; three rounds) gave 3 965, 3 977 and 4 030. The fixed path is sensitive to
  allocation layout; the raw path is not.
- Machine code (`objdump -d` of `crates/core/probe_entry2.blood`, `--release`): the fixed kernel's store into
  `Vec<Fixed>` carries a per-element copy-on-write test (a compare of a header word, and a branch to
  `__blood_buf_cow_t_Buf_Fixed`). The raw store into `Vec<i64>` has no such call. The test is not the cost by itself,
  because the fixed kernel on locals is as fast as the raw kernel, and it has the test too.

**Where the time goes, in the whole frame.** The M2 frame is 197 µs: about 191 µs for `hash_world` (of which about
104 µs is BLAKE3 compression over 1 025 blocks, about 52 µs the BLAKE3 gather and tree, and about 30 µs the byte-at-a-time
`push_u64`; see GAP-009) and about 4 µs for the systems. The fixed-point residual is 1.5 µs of that.

**What could not be measured.**
- The cause of the residual 1.5 µs. The evidence points at memory layout and at the element-type store path, but no
  experiment isolated either one. A test that writes `Vec<Fixed>` through a path without the per-element check, and a
  test that places the scene's buffers at controlled offsets, would settle it. Neither was built.
- A pinned machine. The residual is close to the run-to-run spread of the scene bench on this container.

**Risks.**
- A later change to the scene that moves work into the struct (more fields, more systems) may widen the gap silently,
  because the measured gap depends on how the vectors are reached.
- Optimising the scene step for a benchmark would spend effort on under 1 percent of the frame.

**Follow-up work implied.**
- Record the decision: leave the fixed-point scene step as it is, and revisit when the hash is no longer the dominant
  cost.
- If the residual is wanted later: a probe that reads `Vec<Fixed>` through a slice view without the per-element check,
  and a placement test with fixed buffer offsets, in that order.
- Put the hash work ahead of it: a word-wise BLAKE3 gather (the gather is about 52 µs of the 156 µs BLAKE3 pass) and the
  `push_u64_le` change from GAP-009.
