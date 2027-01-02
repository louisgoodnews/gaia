# M8 Agent control: audit

- Commit: e6a60f0
- Date: 2027-01-01
- Milestone: MS-008
- Status on this commit: active
- Verdict: Partial — list, step, record-header reads, schema files, and dispatch-time rights exist, but this commit does not meet M8: no scripted agent finds or explains a seeded fault through the protocol, the schema gate does not check the implemented types, and CLI parity checks names rather than the same effect.

Judged against `docs/planning/milestones/MS-008-m8-agent-control.md` and EPIC-022 through EPIC-026 (STORY-026 through STORY-030). Planning status is not evidence. Tests below were read, not run. `blood`, `scripts/check.sh`, and `scripts/check-changed.sh` were not executed.

## Criteria

### 1. An agent can list a running scene's systems and manifests, step the scene, and read the frame ledger, using only the protocol

Partial.

`gaia.protocol.handle` in `crates/protocol/dispatch.blood` routes four commands: `banner`, `list_systems`, `step`, and `read_frames`. A caller can create a `Session` (`crates/protocol/session.blood`), step it, and read record headers back through `handle`. That is an in-process API. `app/main.blood` never calls it. There is no other agent program. The milestone leaves network control out of scope; it does not leave out "using only the protocol."

What the tests actually check:

- `crates/protocol/list_systems_tests.blood` asks `handle` for indexes 0 and 1 and expects count 2, names `kick` and `motion`, and the manifest strings hardcoded in the test (`Velocity`, `Position`, budgets 50 and 150, `strict`). It also compares those fields to `gaia.scene.scene_systems()`.
- `crates/protocol/step_tests.blood` steps one frame at a time across `gaia.scene.FRAMES`, and once for the whole run, and expects each response hash to equal `gaia.scene.run_scene()`'s trace hash. A step of zero frames is expected to fail with `Refusal.NoFrames`.
- `crates/protocol/read_frames_tests.blood` steps the session, then expects `read_frames` headers (`count`, `first_frame`, `frame_count`, `prev_hash`, `hash`) to equal `gaia.ledger.records_in_range` on that same session ledger, including a sub-range and a `NoSuchRecord` refusal.

`list_systems` does not take the session. `crates/protocol/list_systems.blood` calls `gaia.scene.scene_systems()` and returns that static table. `crates/scene/systems.blood` is a hand-written copy of `crates/scene/kick.manifest` and `crates/scene/motion.manifest`, not a read of those files and not a read of the world the session is stepping. The protocol test repeats the same literals. Changing a manifest file alone is invisible to this command. The test would still pass if `list_systems` and `scene_systems` drifted together away from the files.

`read_frames` (`crates/protocol/read_frames.blood`) returns one `Record` header per call: first frame, frame count, previous hash, and record hash. A `Record` in `crates/ledger/record.blood` does not hold frames. Frame facts — per-frame `state_hash`, system id, write set, digest, cost, budget — are what `gaia.ledger.read_frame` returns, and no protocol response carries them. `docs/engine/FRAME-LEDGER.md` defines those facts as what an agent reads to localise a fault. After `step` of many frames, the session ledger stores them (`Session.step_frame` calls `append_frame`), and the protocol will not give them back. `step` returns only the last frame's number and state hash (`crates/protocol/step.blood`). The read test is also circular: it compares the protocol to `records_in_range` on the ledger the protocol just wrote, so a wrong fact still looks consistent.

`Session.step_frame` is not the direct run. `gaia.scene.run_frames` hashes, then `clear_digests`, and builds no ledger. The session takes digests and appends a frame whose `cost_ns` is hardcoded to 0 (`frame_fact` in `crates/protocol/session.blood`). The step test compares hex state hashes only. It does not show that the ledger a direct run would build matches the session ledger. There is no fault input on `StepRequest`, so the scene being stepped is only the clean script.

Gap: an in-crate caller can list a static two-system catalog, advance the clean scene, and read record-chain headers. It cannot list the manifests of the session it is running, and it cannot read the frame ledger's facts through the protocol.

### 2. Every protocol command is versioned, and its request and response schemas are checked in the gate

Partial.

Each command has a `pub const <NAME>_VERSION: u32 = 1` and a TOML file under `crates/protocol/schema/`: `banner.toml`, `list_systems.toml`, `step.toml`, `read_frames.toml`. `crates/protocol/schema/lock.toml` stores version 1 and a SHA-256 digest for each. The gate step `protocol` in `scripts/ci/ci.py` runs `scripts/protocol/check_schema.py`, `scripts/protocol/check_parity.py`, and `python3 -m unittest discover -s scripts/protocol`. This audit did not run that step.

`check_schema.py` fails when a schema file does not parse, a field type is outside `str`, `u32`, `u64`, `i64`, `bool`, the digest changes at the same version, the version disagrees with the lock, the lock and the schema set disagree, or the Blood `*_VERSION` constant disagrees with the TOML version. `scripts/protocol/test_check_schema.py` builds a temporary banner schema and asserts those failures, plus `test_committed_schemas_pass`, which calls `check()` on the repo. That last test was not executed here. On a read of the checker, the digest covers `command`, `version`, `request`, and `response` only (`digest()`), and `served_version_problems` matches only the version constant.

`handle` refuses a version other than `version_of` before the command runs (`Refusal.UnknownVersion`). `crates/protocol/dispatch_tests.blood` covers that for `banner` at `BANNER_VERSION + 1` and at 0, for `step` at `STEP_VERSION + 1`, and for `read_frames` at `READ_FRAMES_VERSION + 1`. It does not mention `list_systems`. The branch exists in `version_of`; the test STORY-027 cites for "each new command" does not include it.

The four TOML field lists match the four Blood structs as they stand today (`BannerRequest` empty, `BannerResponse.text`; `ListSystemsRequest.index` and the nine response fields; `StepRequest.frames`, `StepResponse.frame` and `state_hash`; `ReadFramesRequest.from`, `to`, `index` and the five response fields). The gate does not check that. Adding a field to `StepRequest` in `crates/protocol/step.blood`, or deleting one, leaves `check_schema.py` green until someone edits the TOML. A new arm in `handle` with no schema file is also invisible to `check_schema.py`: it iterates schema files, not the dispatcher. Field order is not in the digest (`json.dumps(..., sort_keys=True)`), which matters once a wire encoding exists. STORY-026 says the wire encoding is not part of that story. It still is not in the tree.

Gap: versions and schema files are gated. The implemented request and response types are not, and the set of commands is whatever TOML files exist, not whatever `handle` runs. Unknown-version refusal is untested for `list_systems`.

### 3. A scripted agent finds and explains a seeded fault through the protocol alone, and the protocol refuses any command outside the agent's declared rights

Not met.

No protocol command, test, or procedure finds a seeded fault. `crates/protocol` has no reference to fault injection. `StepRequest` cannot select a fault. `Session.step_frame` always calls `gaia.scene.run_system`, not `gaia.scene.run_system_with_fault` (`crates/scene/fault_inject.blood`). The scored localiser is `localise` in `crates/scene/fault_query.blood`: it calls `gaia.ledger.records_in_range` and `gaia.ledger.read_frame` on two ledgers and names a system from digest differences. It does not call `gaia.protocol`. `docs/engine/FAULT-PROCEDURE.md` fixes that M2 procedure (ledger query interface, at most five calls, 18 of 20). It is not a protocol procedure, and it was not rewritten for M8. EPIC-026 and STORY-030 are still backlog with unchecked criteria: name system and frame for at least 18 of 20 faults using only the protocol, refuse and log an out-of-rights command during the diagnosis, record the procedure before scoring. None of those artifacts exist. Logging is not implemented anywhere in `handle`; a refusal is only a `fail` value.

The current responses could not carry the explanation even if a script called them. Naming a system needs the per-frame state hash and the per-system digest (`docs/engine/FRAME-LEDGER.md`, `docs/engine/FAULT-PROCEDURE.md`). `read_frames` returns neither. `step` returns one trailing state hash and no system id.

Rights are not an unused field. `handle` calls `Rights.permits` before the version check and before the command (`crates/protocol/dispatch.blood`). `crates/protocol/rights_refusal_tests.blood` builds a session with every flag but one (`all_but`) and expects `Refusal.NotPermitted` for `banner`, `list_systems`, `step`, and `read_frames`. A second test sends a 5-frame step without the step right and expects step count 0, an empty ledger, and a world equal to `gaia.scene.start_world()` on position and velocity. A third test sends the same request as `Rights.operator()` and expects the step count, the facts, and the world to change, so the unchanged check is not trivially true. `crates/protocol/rights_tests.blood` only checks `Rights.permits` on `observer`, `operator`, and `none`. Those four tests would stay green if `handle` stopped reading the flags. The refusal tests are the ones that call `handle`. They were not run in this audit.

The check is not a rights boundary:

- The caller passes the flags. `Session.new(rights)` (`crates/protocol/session.blood`) stores whatever `Rights` it is given. `Rights.operator()` is public and allows every command. There is no agent identity and no rights file. STORY-028 says the gate does not cover rights because they are not a schema or a file.
- `banner`, `list_systems`, `step`, and `read_frames` are public and do not call `Rights.permits`. Only `handle` does. A caller in this process skips the refusal by calling `step` directly.
- Constructors `none`, `observer`, and `operator` are conveniences. The refusal tests themselves build a raw `Rights { ... }`, so any caller who can name the fields can set them.

Gap: the diagnosis half of the criterion is absent, and the protocol cannot return the facts that diagnosis needs. The refusal half is a real check on `handle`, tested per command in source, and it is not enforced on the command functions or against any declared agent other than the caller-chosen struct.

### 4. Every action in the Gaia CLI has a protocol command with the same effect, and a test checks that no CLI action is missing from the protocol

Partial.

The CLI has one action. `app/main.blood` writes `gaia.core.banner()` to stdout and exits. `app/cli_actions.toml` maps `gaia.core.banner` to `banner`. `gaia.protocol.banner` returns `gaia.core.banner()` (`crates/protocol/banner.blood`). `crates/protocol/banner_tests.blood` asserts the `handle` response text equals `gaia.core.banner()`. `crates/protocol/dispatch_tests.blood` asserts that text is `gaia 0.1.0\n`, which is what `crates/core/lib.blood` builds from `VERSION`. Neither test runs the `gaia` binary or reads its stdout. STORY-029 says the CLI writes that value unchanged. That is true of the source on this commit; it is not a checked effect.

`scripts/protocol/check_parity.py` is the missing-action check, invoked from the same `protocol` gate step. It takes qualified `gaia.*(` calls from `app/*.blood`, skips `*_tests.blood` and `//` comments, and requires each call in `app/cli_actions.toml`. It then requires the declared protocol name to be a schema file stem other than `lock.toml`, and requires the substring `Request.<PascalCase>(` somewhere in `crates/protocol/dispatch.blood`. `scripts/protocol/test_check_parity.py` covers a missing call, a stale row, a missing schema, a missing substring, a bad table, and `test_the_repository_passes`. Those tests were not run here.

That checker does not compare effects. The `protocol = "banner"` string is a human claim. Any other command name that has a schema and appears as `Request.Whatever(` in `dispatch.blood` satisfies the gate. The substring matches `version_of` and `command_of` (`Request.Banner(_)`), not the arm that runs the command. A comment with that text would also pass. The unit tests assert those name and routing failures. They do not assert that the CLI and the protocol do the same thing.

`gaia.core.banner` is the only call in `app/` today, so the table is not yet hiding a second action. The goal text in MS-008 says every CLI action, now or later. The gate will notice a new `gaia.` call. It will not notice that the mapped command does something else.

Gap: the one CLI action and the banner command both return the core banner string, and a test asserts that for the protocol side only. The test that is supposed to stop drift checks that names are listed and mentioned in `dispatch.blood`. It does not check the same effect.

## Overclaims

Roadmap and epic status on this commit mark EPIC-022, EPIC-023, EPIC-024, and EPIC-025 done, and their story checkboxes are ticked. The milestone checkbox for each exit criterion is still open. The done marks are not what the code shows.

- STORY-026 says the gate fails when a command changes without a version bump. `scripts/protocol/check_schema.py` fails when the TOML digest changes. A change to the Blood request or response struct does not fail it. The story's "throwaway copy" failures were not re-run here.
- STORY-027 says `dispatch_tests.blood` refuses an unknown version for each new command. `list_systems` is not in that file. It also says the listed manifest values equal `kick.manifest` and `motion.manifest`. `crates/protocol/list_systems_tests.blood` never opens those files. It compares `handle` to `scene_systems()` and to literals. It says a 600-frame step matches the direct run. The test compares the last state hash to the trace, not the run's ledger.
- STORY-028 says a command outside the agent's rights is refused, with a test for each command. The `handle` tests exist and are written against `NotPermitted`. The story also reports a mutation run (five failures, then 24 of 24). That run was not repeated for this audit, and the rights value is still chosen by the caller. The note that the schema gate does not cover rights is accurate.
- STORY-029 says every CLI action has a protocol command with the same effect, and describes `check_parity.py` as that proof. The script checks presence of a declared name, a schema file, and a `Request.` substring. `banner_tests.blood` checks the banner string against `gaia.core.banner()`, not against the CLI process. The story says a throwaway `gaia.core.version()` call failed the parity check, and that `scripts/check.sh --fast` passed. Neither was re-run here.
- EPIC-023's acceptance says the step result matches a direct run and the ledger read matches the ledger's own read. The step evidence is the state-hash trace. The ledger evidence is record headers from the same session, not `read_frame`.
- EPIC-026 is correctly still backlog. Nothing in the protocol tree should be read as that epic having started.

## Not reviewed

- No test or gate command was executed. Assertions above are what the source requires, not a run result. Counts such as "24 of 24" and "the real tree passes" appear only in story notes and are not confirmed.
- Blood's calling convention for `mut` session arguments was not checked beyond the way the tests are written. If a refused `handle` did not update the caller's session, the "changes nothing" test would be the thing that fails; it was not run.
- M2's fault score (`crates/scene/fault_score.blood`, `docs/engine/FAULT-PROCEDURE.md`) was not re-scored. It is cited only as the procedure the protocol does not use.
- Milestones other than MS-008, the Vulkan bindings, and the ledger format's own hash tests were not reviewed.
- Network control, a GUI, and commands that edit the repository are out of scope in MS-008 and were not looked for as missing M8 work.
- The worktree was read at `e6a60f0` (`e6a60f082fd60077625267c3e090b33792d8e0c6`). Later edits from the session still implementing M8 are outside this report.
