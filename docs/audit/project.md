# Project audit

- Commit: e6a60f0 (`e6a60f082fd60077625267c3e090b33792d8e0c6`)
- Date: 2027-01-01
- Verdict: The planning files mark M1–M3 done and M8 in progress, but the front door still says the next milestone is M2, M1 is closed with two exit criteria open, and M8's four exit criteria are still unchecked, so the repository's account of itself does not hold.

## Milestones

### M1 Decide — overclaimed

`docs/planning/milestones/MS-001-m1-decide.md` and `docs/planning/ROADMAP.md` say done. Two of the three exit criteria are still open in that file.

The criterion most likely to be overclaimed is "The open questions in the contract (section 14) are closed." The box is unchecked. `docs/engine/CONTRACT.md` section 14 says "None," and `docs/vision/VISION.md` section 11 says the questions are closed, but section 10 still writes questions 1 and 3–9 as open. The same questions sit as open or merely accepted gaps: graphics (`GAP-013`), chunking (`GAP-014`), context cost (`GAP-015`), dispatch (`GAP-016`), licence (`GAP-017`). Closing M1 on that sentence is not earned.

The other open box, the Blood baseline, is stale paperwork rather than missing work. `TASK-017` and `STORY-007` are done, and `docs/vision/VISION.md` section 3.1 records the 4096-entity scene on this container (fixed point about 5 600 ns/frame after `TASK-026`, raw `i64` about 4 000). The milestone does not tick the box the vision treats as the outcome.

The ticked ADR line is only half a completion. It says ADR 0002 and ADR 0003/0009 are implemented, ADR 0004 only on lavapipe, and ADR 0005, 0006 and 0007 rescheduled. `TASK-006` is still `in-progress`; `GAP-004` says the NVIDIA run has not been done. `docs/adr/0005-wayland-and-evdev-input.md` still says "Keymap parsing is NOT decided," while ADR 0008 / `DEC-009` decide an owned parser that `DEC-009` itself says has not been written (`crates/theia` is not in the tree).

### M2 Replay — partial

`docs/planning/milestones/MS-002-m2-replay.md` ticks all three exit criteria. The code covers a narrower reading of each than the vision's M2 paragraph (`docs/vision/VISION.md` section 11), which still describes M2 as the proof of approaches 6.1 and 6.3 and does not itself say M2 is done.

The criterion most likely to be overclaimed is "Five seeded manifest violations are caught; five clean systems raise no alarm," read as vision 6.10. What exists is a text checker. `docs/engine/SYSTEM-MANIFEST.md` says `tools/manifest/fixtures/clean/` (five files) must raise nothing and `violations/` (five files) must raise exactly five schema rules, and that this runs under `blood test tools/manifest`, not as a behaviour check of live systems. `GAP-011` records the rest: `observed_writes` is written by hand, reads are not checked, and budgets are not measured. The scene itself has two manifests, `crates/scene/kick.manifest` and `motion.manifest`, not the ten systems in vision 6.10. The gate does run that checker: `scripts/ci/ci.py` has a `manifests` step (`blood run tools/manifest`).

The hash criterion is a real test and a thin context. `crates/scene/replay_tests.blood` asserts a default run and a replay of its log do not diverge. `TASK-020` says the two runs differ only in the input source, there is no scheduler, systems do not go through Themis columns, and the undeclared-read compile check is manual. `gaia.cronus` from vision 6.1 is not a package. `workspace.blood` members are `app`, `crates/*`, `tools/manifest`, `tools/regionbench`, `tools/vkgen`.

The 18-of-20 criterion has a recorded pass and an open epic box. `docs/engine/FAULT-PROCEDURE.md` section 9 records 20 of 20 on the digest query, at most 3 calls, and `crates/scene/fault_tests.blood` names that test. The same file pins the older state-only procedure at 10 of 20. `EPIC-009` is `done` while its only acceptance box, the 18-of-20 line, is still open. `EPIC-010` is still `ready` with "Two machines with different core counts produce matching per-step hashes" unchecked; `GAP-005` is open; `STORY-010` is `done` and claims the epic's criteria are met. `GAP-012` accepts that the per-step hash is a whole-world hash, not the incremental Merkle root vision 6.3 describes.

### M3 Store — partial

`docs/planning/milestones/MS-003-m3-store.md` ticks vision 6.2 and then qualifies it. The mark is earned for the library tests the stories describe, and overclaimed if "the success tests pass" means the gate proves them.

The criterion most likely to be overclaimed is 6.2(b), the lock-free read phase whose write is refused by the compiler. `STORY-013` says `crates/store/compile_fail/run.sh` is run by hand and is not a step in `scripts/ci/ci.py` (no `compile_fail` step exists). The "no lock" claim is a one-off `blood build --emit ir` probe recorded in that story, not a gate check. The freeze is the lifetime of a `Frozen` view, not a phase block. 6.2(a) is the part that holds up in the tree: `crates/store` and `STORY-012` describe a generation check that returns `HandleError.Stale` in both debug and release. 6.2(c) is the matched-control result in `STORY-014`: reset minus a scratch reset is 0 ns at 10 through 1 000 000 objects, while the absolute window still rises (the milestone's own "about 28 ns to 36 to 53 ns"). Vision 6.2's static and dynamic regions are not packages; only `crates/region` (frame scratch) and `crates/store` are.

### M4 Build — planned, not implemented

`MS-004` is `planned`, with all three boxes open. `EPIC-005` and `EPIC-011` are `ready` with 0/1 stories closed; `EPIC-016` is backlog. `TASK-012` (gpak v0 spec) is `ready`, `TASK-014` is blocked on it, `TASK-025` (build-twice gate) is `ready`. There is no `docs/engine/gpak-v0.md`, which `docs/engine/CONTRACT.md` section 8 says appears once `TASK-012` lands, and no gpak reader, writer, or `gaia inspect`. `scripts/ci/ci.py` has no reproducibility step. BLAKE3-256 in `crates/core/blake3_hash.blood` is the `TASK-013` primitive, not a pack format. Nothing on this commit is gpak.

### M5 Render — planned, not implemented

`MS-005` is `planned`. `EPIC-002`, `EPIC-003` and `EPIC-004` are `ready` with open criteria (device on Mesa and NVIDIA, a Wayland window, a shader that compiles to SPIR-V). No rasteriser draws the M2 scene, and there is no neural pass. What does exist is earlier binding work, and it is not a renderer: `crates/prometheus` is generated Vulkan bindings plus a lavapipe smoke test, and the `vk` gate step only checks that the generator output is current. `TASK-007` (Wayland bindings) and `TASK-010` (shader IR) are `ready`. Both still say `milestone: MS-001` in their front matter even though the epics were moved to `MS-005`. There is no `crates/theia`, no Wayland XML binding, and no shader IR. ADR 0008's parser is a decision, not code.

### M6 Network — planned, not implemented

`MS-006` is `planned`. Both boxes are open: rollback over the M2 scene, desyncs through Merkle roots. The only epic on the roadmap under M6 is `EPIC-018`, post-M5 performance, status backlog. There is no `gaia.tethys`, no rollback package, and no network crate. `GAP-012` defers the chunked Merkle root to M6. The per-step hash in `crates/phoebe` is not that root.

### M7 Explore — planned, not implemented

`MS-007` is `planned`. Its one box is open. `EPIC-019` and `EPIC-020` are backlog performance epics with 0/1 stories closed. Nothing in the tree chooses or prototypes vision 6.5, 6.7 or 6.8. `GAP-016` (dispatch for interaction rules) is still unresolved. That matches the milestone file. It does not match a reading of the vision as if exploration had started.

### M8 Agent control — active, one criterion close, one not started

`docs/planning/milestones/MS-008-m8-agent-control.md` is `active` and all four exit boxes are open. `docs/planning/ROADMAP.md` shows `EPIC-022` through `EPIC-025` done and `EPIC-026` backlog. The milestone was not updated to match the epics, and the epics do not meet the milestone's wording.

1. List, step, and read the ledger through the protocol only. `EPIC-023` / `STORY-027` are done in-process. `crates/protocol/dispatch.blood` routes `list_systems`, `step` and `read_frames` on a `Session`. The tests compare those calls with `scene_systems()`, `run_scene` and `records_in_range`. There is no agent and no running process. `app/main.blood` prints `gaia.core.banner()` and exits. An outside caller cannot drive a scene with only the protocol, because nothing speaks it except the library.

2. Versioned commands, schemas checked in the gate. This is the furthest along. `crates/protocol/schema/lock.toml` locks `banner`, `list_systems`, `read_frames` and `step` at version 1. `handle` fails with `Refusal.UnknownVersion` when the envelope version is not the one the command speaks. `scripts/ci/ci.py` step `protocol` runs `scripts/protocol/check_schema.py` and `check_parity.py`. The box is still open on the milestone. The set is the four commands that exist, not a protocol that covers the engine.

3. A scripted agent finds a seeded fault through the protocol, and rights are enforced. Split. Rights are implemented and tested: `EPIC-024` is done, and `handle` refuses a command the session's rights do not permit before it runs. Fault diagnosis through the protocol is not started: `EPIC-026` and `STORY-030` are backlog, and their boxes (18 of 20 through the protocol, refusal during that diagnosis, procedure fixed before scoring) are open. The M2 procedure in `docs/engine/FAULT-PROCEDURE.md` reads `crates/ledger` directly. It is not a protocol client. The combined exit criterion is not met.

4. Every CLI action has a protocol command with the same effect, and a test guards the gap. `EPIC-025` is done and the gate runs `check_parity.py`. `app/cli_actions.toml` lists one action, `gaia.core.banner` → `banner`. Parity holds because the CLI does nothing else. `list_systems`, `step` and `read_frames` have no CLI action, so the criterion does not give an agent the scene controls the milestone's goal describes ("every action available through the CLI, now or in the future"). `GAP-018`'s title still says the milestone "has draft criteria and no protocol."

## Cross-cutting

`README.md` Status does not describe this commit. It says M1 is done, "the open decisions are closed," the baseline is measured, and "The next milestone is M2, Replay." The baseline sentence matches `docs/vision/VISION.md` section 3.1. The "next milestone" sentence does not: `docs/planning/ROADMAP.md` marks M2 and M3 done and M8 active, and the tree contains `crates/scene`, `crates/store`, `crates/region` and `crates/protocol`. "Open decisions are closed" repeats the overclaim in vision section 11. The known-limits paragraph (lavapipe only, figures from one unpinned container) is the part that still matches `GAP-004` and vision section 3.1.

`CHANGELOG.md` stops at the first wave of M2. It does not mention the store, the region, the fault score, or the protocol, so it neither records M3 and M8 nor supports a claim that they shipped. The Added entry that lists "Wayland and evdev input; a Gaia shader IR compiled to SPIR-V; the `.gpak` container" beside the implemented numerics and Vulkan bindings is not backed by code. The Changed entry then reschedules ADR 0005 and 0006 to M5 and ADR 0007 to M4, which is the accurate line, and it is easy to miss.

Done items whose own boxes are still open:

- `MS-001` is `done` with the section-14 box and the baseline box open.
- `EPIC-009` is `done` with the 18-of-20 acceptance box open, while `STORY-009` ticks the same claim.
- `STORY-010` is `done` and ticks "the epic's acceptance criteria for this part are met" while `EPIC-010`'s only criterion is open and the epic is `ready`.
- Done tasks routinely leave the template definition-of-done boxes unchecked (`TASK-017`, `TASK-020`, `TASK-021`, `TASK-023`, among others). `TASK-041` is explicit: status `done`, and "`scripts/check.sh` passes" is open because "the full gate was not run."

Rescheduled ADRs are still easy to read as finished work. ADR 0005, 0006 and 0007 are **accepted**, not superseded and not marked rescheduled (`docs/adr/0005-wayland-and-evdev-input.md`, `docs/adr/0006-gaia-shader-ir-to-spirv.md`, `docs/adr/0007-gpak-content-addressed-container.md`). `docs/engine/CONTRACT.md` section 13 lists Wayland and evdev, the shader IR, and `.gpak` in the "Decided" table next to decisions that have code, and sections 6–8 state them in the present tense ("Windowing is Wayland only", "Shaders are written in Gaia's shader IR", "Assets are stored in `.gpak` containers"). The only place that says they were rescheduled is `MS-001` and the changelog's Changed section. `TASK-007`, `TASK-010` and `TASK-012` are still `milestone: MS-001` even though `EPIC-003` and `EPIC-004` are `MS-005` and `EPIC-005` is `MS-004`. Input, shaders, and gpak are not done.

`docs/vision/VISION.md` section 11 says the M8 protocol "is not yet specified in section 6." That sentence is stale in the other direction: `crates/protocol` and the `protocol` gate step are on this commit. Section 6 still has no protocol specification, which matches `GAP-018`'s desired state and not the code.

Risks the project has already recorded as realised:

- `docs/engine/RECOMMENDATIONS-MEASURE.md` says the M2 risk "the ledger's volume cost may exceed the 5% budget" (`MS-002`) "is already realised" when the budget is read against the scene frame: about 43 to 44 percent against 5 percent, and the failure is time, not volume. `MS-002` still states that risk as something that may happen. `docs/engine/LEDGER-FAULT-LOCALISATION.md` opens with the same claim: the ledger as shipped "is already above the 5 percent frame-time budget on the M2 scene."
- `GAP-022` later picks a different base, 16.67 ms, on which the same cost is a pass. `STORY-024` records about 203 µs a frame, 1.22 percent of that base, and `docs/engine/LEDGER-FAULT-LOCALISATION.md` (section "Cost of the ledger with the digests") says that pass was taken on a pre-merge harness and is "pending re-measurement on `origin/main`." None of those rows was measured on this commit. The realised-risk sentence and the later pass are both in the tree; only the pass depends on a base the milestone never adopted, and on a harness this commit's own note says is not this tree.
- `GAP-024` records that the 83 µs ledger figure from `TASK-028` did not reproduce (measured median 131 µs in that note). `LEDGER-FAULT-LOCALISATION.md` keeps the 83 µs row labelled "not reproduced."

## Outside this commit

This audit is only `e6a60f0` in this worktree, which was clean when it was read. Local uncommitted work elsewhere is out of scope and was not reviewed: M4 worktrees, and a dirty BLAKE3 edit and `DEC-012` on the main checkout. Nothing in those trees is part of the verdict above.
