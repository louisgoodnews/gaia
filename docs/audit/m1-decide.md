# M1 Decide: audit

- Commit: e6a60f0 (`e6a60f082fd60077625267c3e090b33792d8e0c6`)
- Date: 2027-01-01
- Milestone: MS-001
- Verdict: partial. The dependency gate and the Q32.32 code are in the tree, and the two questions that used to sit in contract section 14 have later ADRs, but ADR 0004 is not finished, ADRs 0005 to 0007 are not cleanly rescheduled, and the Blood baseline is not one recorded measurement.

The milestone file marks MS-001 `done` and checks the first exit criterion. That status is not supported. Roadmap section MS-001 lists only EPIC-001, EPIC-006, and EPIC-007, all `done`. The ADRs those epics do not cover are judged below because the exit criteria name them.

## Criteria

### The decisions in ADRs 0002 to 0007 are implemented or explicitly rescheduled

Partial. Two of the six sub-bullets are met. The checked box in `docs/planning/milestones/MS-001-m1-decide.md` is not.

#### ADR 0002, dependency gate

Met. `scripts/deps/check_deps.py` rejects any manifest dependency that is not a package name in this workspace, which is the rule in ADR 0002 and contract section 3. Blood's `std` is not a manifest entry, as the script's header says. `scripts/ci/ci.py` runs that script as the `deps` step, then `scripts/deps/test_check_deps.py`. That file has six tests. `test_third_party_dependency_fails` seeds a `uint` dependency and expects a failure. `test_pkg_dependency_with_a_dotted_name_fails` seeds `blas.core`. The manifests read for this audit (`app`, `crates/*`, `tools/manifest`, `tools/regionbench`, `tools/vkgen`) name only `gaia` packages, or no `deps` at all. The seeded failure is a unit test of `problems()`, not a checked-in run of `ci.py` on a scratch copy. TASK-015's resolution claims that scratch-copy gate run. No such log is in the tree.

#### ADR 0003 / ADR 0009, fixed-point

Met, as an implementation, with a stale unverified note. ADR 0003's status line says it is superseded by ADR 0009. `crates/core/fixed.blood` is Q32.32 in `i64`. `mul` calls `std.u64.mul_wide` and fails with `FixedError.Overflow` instead of wrapping. `fixed_mul_tests.blood` includes the edges ADR 0009 names: min×min and max×max fail, and products with `0`, `1`, `-1`, and `2147483648` are present. Count of `test` lines: 37 in `fixed_mul_tests.blood`, 40 in `fixed_addsub_tests.blood`, 29 in `fixed_div_tests.blood`, 61 in `fixed_sqrt_tests.blood`, 167 in total. TASK-002's resolution says 168 cases in four files. Its notes still say 106 cases in three files. The Python reference model named in TASK-002 is not in the repository. The tests are frozen expectations, not a model the gate re-runs.

The signed product does not use the hi-word correction ADR 0009 specifies. It multiplies magnitudes and applies a sign (`fixed.blood`, `mul`). TASK-002's notes assert that this matches. ADR 0009's consequences, DEC-008 ("Still unverified"), and DEC-010 still say the signed wrapper is unverified and that only the unsigned `2^32 × 2^32` probe was done. Those sentences are behind the tests. They were not updated, and no later ADR says the condition is closed.

Trig, which ADR 0003 required and EPIC-001 counts, is in the tree. `scripts/trig/gen_trig.py` writes a 1025-entry quarter sine and a SHA-256 digest. `crates/core/trig_table.blood` records that digest as `502d44673b20f80f7e92e9f491b5fe92be98cf67606ec5e1c31de3f01cc3be9d`. `scripts/ci/ci.py` has a `trig` step that runs `gen_trig.py --check`. `crates/core/trig.blood` looks up `sin_turn` and `cos_turn` at 4096 steps per turn. This audit did not recompute the digest.

#### ADR 0004, Vulkan on lavapipe, NVIDIA still open

Partial. The lavapipe half has code and a prose record. The NVIDIA half is neither implemented nor rescheduled.

`tools/vkgen` is a Blood generator. `scripts/ci/ci.py` step `vk` runs it with `--check` against `crates/prometheus/spec/vk.xml`. `tools/vkgen/tests.blood` has eight tests. `crates/prometheus/loader.blood` is the runtime loader (ADR 0010). `crates/prometheus/smoke_tests.blood` enables `VK_LAYER_KHRONOS_validation`, creates an instance, enumerates devices, creates a device and a graphics queue, and destroys them. `scripts/ci/ci.py` does not name a driver. The smoke test runs only because the `test` and `test-release` steps are `blood test` of the whole workspace. The test prints the device name with `dbg`. It does not assert lavapipe, Mesa, or a version.

The lavapipe figures are only in TASK-006's resolution: device `llvmpipe (LLVM 20.1.2, 256 bits)`, `mesa-vulkan-drivers` 25.2.8, driver version 104865800, API version 4211006, vendor `0x10005`, validation layer `vulkan-validationlayers` 1.3.275.0-1. There is no saved test log beside that paragraph. TASK-006 stays `in-progress`. GAP-004 is `open` and says the NVIDIA run has not been done. EPIC-002's acceptance line is unchecked and demands Mesa and NVIDIA. ADR 0004 and contract section 5.6 still require both. ADR 0010 repeats that requirement and says the NVIDIA ICD layout is not verified. Moving EPIC-002 to MS-005 on the roadmap does not reschedule the decision. MS-001's own sub-bullet says the NVIDIA run is still open, and the parent box is checked anyway.

#### ADR 0005, rescheduled to M5

Partial. The epic moved. The work items and the ADR did not.

EPIC-003 has `milestone: MS-005` and is listed under M5 in `docs/planning/ROADMAP.md`. Its acceptance line is unchecked. There is no Wayland or evdev code in the tree, only the ADR, DEC-005, and the planning items. MS-005's exit criteria are a reference rasteriser and one neural pass. They do not take the Wayland work.

STORY-003, TASK-007, and TASK-009 still say `milestone: MS-001` and are `ready`. ADR 0005's status is `accepted`, not deferred. Its decision text still says "Keymap parsing is NOT decided" and that keyboard text input is not implemented until TASK-008. TASK-008 is `done` and points at ADR 0008. ADR 0005's status line does not say that ADR 0008 supersedes the keymap question, which is the pattern ADR 0004 uses for ADR 0010.

#### ADR 0006, rescheduled to M5

Partial, for the same split. EPIC-004 has `milestone: MS-005` and is on the M5 roadmap list, with the acceptance line unchecked. No shader IR, SPIR-V emitter, or validator is in the tree. STORY-004 and TASK-010 still say `milestone: MS-001` and are `ready`. TASK-011 is `blocked` and still `milestone: MS-001`. ADR 0006 is `accepted`. MS-005 does not name the shader path in its exit criteria. Contract section 7 still states the shader rules as current, with the script mark deferred until TASK-011.

#### ADR 0007, rescheduled to M4

Partial. The epic moved, one piece was implemented, and the container was not.

EPIC-005 has `milestone: MS-004` and is on the M4 roadmap list, acceptance unchecked. MS-004's exit criteria are two-machine hashes, hot reload, and a reproducibility gate. They do not name `.gpak`. `docs/engine/gpak-v0.md`, which contract section 8 says lands with TASK-012, is not in the tree. TASK-012 is `ready`. TASK-014 is `blocked`. Both still say `milestone: MS-001`, as does STORY-005.

TASK-013 is `done` and still tagged MS-001. `crates/core/blake3_hash.blood` and `blake3_compress.blood` exist. `crates/core/blake3_tests.blood` has 35 `test` lines, including `blake3 of 102400 bytes` expecting `bc3e3d41a1146b069abffad3c0d44860cf664390afce4d9661f7902e7943e085`. That is an implementation of the hash half of ADR 0007, not a reschedule of the ADR. ADR 0007 remains `accepted`.

### The open questions in the contract (section 14) are closed

Partial. The section now says "None." The two questions it used to list have later records, and one of them is still written as open in the ADR the contract cites for input.

At commit `54dd2dc`, section 14 listed two questions and said an agent must not assume an answer: keyboard keymap parsing (TASK-008), and whether Blood has `i128` and whether `dlopen` is usable (TASK-001, TASK-004). The current section replaces that table with one sentence. It does not show the old rows as closed, and the milestone checkbox for this criterion is still empty.

The keymap choice is recorded in ADR 0008 and DEC-009, and contract section 6.3 now cites ADR 0008. ADR 0005, still the ADR named in the contract's input heading, says the choice is not made. GAP-001 is `resolved`, but its "Current state" still says Gaia has no keymap decision. ADR 0008 also says the `wl_keyboard` format enum and the NUL rule are not yet checked against `wayland.xml`. The question has an answer and an open verification condition, and the older ADR denies the answer.

The integer and loader questions are recorded in ADR 0009 and ADR 0010. `workspace.blood` pins `toolchain: "0.0.24"`. TASK-001 and TASK-004 say the probes were not committed. DEC-008 still lists the signed product, `mul_hi` lowering, the non-entry `dlopen` probe, and the NVIDIA ICD packaging as unverified. Those conditions are not the original yes/no questions, but section 14's "every question ... has a recorded decision" is broader than the evidence.

Vision section 10 is a different list, and it is not closed. Question 2 is marked resolved by ADR 0001. Questions 1 and 3 are still written as open. Section 6.3 still says "the numeric choice is open (section 10)." Section 11 then says the M1 outcome is that "the open questions are closed (contract section 14)." That sentence treats section 14 as covering vision questions 1 to 3. It does not.

### The Blood baseline is measured on one small scene and recorded

Partial. One small scene is in the tree. What is recorded is several rounded figures that do not agree, on a machine the vision itself says is not a reference machine.

`crates/core/scene_bench.blood` sets `ENTITIES` to 4096. `bench_scene_fixed` and `bench_scene_raw` time one step. The file also has `test "a frame of the fixed-point scene allocates nothing"` with `@budget(max_heap_allocs: 0)`. `crates/core/scene.blood` is the step: fixed-point, a fast path, and raw `i64`. This audit did not run `blood bench`, so none of the timings below were reproduced.

Vision section 3.1 is the place TASK-017 says the measurement was written. It names this container: Intel Xeon at 2.10 GHz, 4 cores, 15 GiB RAM, Linux 6.18, Blood 0.0.24 at `-O3`. The table says `blood bench`, 30 samples, median ns per frame, and that three runs agreed within about 2%. The same section then says single runs vary by about 30%, and that the machine is not pinned and is not a reference machine for absolute speed. The table:

- Fixed point before TASK-026: about 8 600 ns, p95 not recorded.
- Fixed point after TASK-026: about 5 600 ns, p95 not recorded.
- Raw `i64`: about 4 000 ns, p95 about 4 150 ns.

Other files record other numbers for the same claim:

- TASK-017's resolution: fixed point about 7 700 ns, raw about 4 000 ns, about 1.6 times the Rust `i128` rival.
- TASK-026's description repeats about 7 700 ns, about 4 000 ns, and about 4 800 ns for the Rust rival. Its resolution says about 8 600 ns down to about 5 600 ns. Its notes also say an interleaved median of about 8 300 ns, and that the raw variant ranged from about 4 000 to 6 900 ns.
- `docs/engine/RECOMMENDATIONS-DESIGN.md` says `bench_scene_fixed` 5,722 ns and `bench_scene_raw` 4,278 ns, and that these match vision 3.1 within its noise.
- `docs/engine/RECOMMENDATIONS-MEASURE.md`, GAP-020, records a later alternating run: `bench_scene_fixed` median 5 539 ns (spread 5 466 to 5 660) and `bench_scene_raw` median 3 995 ns (spread 3 873 to 4 108). The same table cites `crates/core/probe_fixed.blood`. That file is not in the tree.
- GAP-023's decision still calls the TASK-017 baseline "about 7,700 ns a frame," which is the pre-optimisation story, not the vision table's after row.

Vision section 3.1 also says the zero-allocation budget test passes. The test is in the source. A pass is not recorded anywhere except that sentence. p95 for both fixed-point rows is explicitly "not recorded." There is no `blood bench --save` output in the commit. The criterion asks for a measured baseline recorded on one small scene. The scene is there. A single baseline is not.

## Overclaims

- `docs/planning/milestones/MS-001-m1-decide.md` sets `status: done` and checks "ADRs 0002 to 0007 are implemented or explicitly rescheduled." ADR 0004's NVIDIA run is open in TASK-006 and GAP-004. The reschedules of ADRs 0005, 0006, and 0007 leave the stories and tasks on `milestone: MS-001`.
- `docs/planning/ROADMAP.md` marks EPIC-001, EPIC-006, and EPIC-007 done, and their acceptance boxes are checked. EPIC-001 says the integer tests pass. EPIC-007 says the baseline is recorded in the vision. Neither a passing test run nor one baseline figure is in the tree.
- Vision section 11 says "M1, Decide (done)", that contract section 14 closed the open questions, and that the baseline was measured. Section 10 still lists questions 1 and 3 as open, section 6.3 still says the numeric choice is open, and section 3.1's table does not match TASK-017.
- `CHANGELOG.md` says M1 is done and that ADRs 0005 and 0006 moved to M5 and ADR 0007 to M4. The changelog does not say that the child stories are still filed under MS-001, or that BLAKE3 already landed.
- TASK-002 says the cases were checked against an independent Python reference model. That model is not in the commit. The same task's two counts, 168 and 106, do not match the 167 `test` lines in the four files.
- `docs/engine/RECOMMENDATIONS-DESIGN.md` says 5,722 ns and 4,278 ns match vision 3.1. The vision's after row is about 5 600 and about 4 000, and the measure note's later medians are 5 539 and 3 995. "Match" is not a number the vision contains.
- ADR 0009, DEC-008, and DEC-010 still say the signed product is unverified. That understates the tests in `fixed_mul_tests.blood`, and it also means the decision record has not accepted those tests as closing the condition.

## Not reviewed

The compiler, the test runner, and the benches were not run. `blood`, `scripts/check.sh`, and `scripts/check-changed.sh` were out of scope. Nothing in this report is a fresh pass, fail, or timing.

Not checked, because each one needs that run or a file the commit does not contain:

- Whether the 167 fixed-point tests, the six trig tests, the 35 BLAKE3 tests, or the Vulkan smoke test pass.
- Whether `gen_trig.py --check` agrees with `trig_table.blood`, beyond the digest string sitting in that file.
- Whether `check_deps.py` exits 0 on this workspace. The manifests were read. The script was not executed.
- The lavapipe versions in TASK-006. No log file holds them, and the smoke test does not assert them.
- TASK-001, TASK-004, and TASK-016. Their resolutions say the probes were scratchpad work and were not committed. The feature statuses in vision section 3.1 were not re-derived from Blood's guide.
- The rows in `RECOMMENDATIONS-MEASURE.md` that depend on `crates/core/probe_fixed.blood`. That file is absent, so those rows cannot be tied to a source file in this commit.
