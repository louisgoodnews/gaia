---
id: TASK-037
type: task
title: "Use the loop's step hash as the ledger state hash"
status: done
resolution: completed
priority: medium
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-027]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: [ae99341]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-037: Use the loop's step hash as the ledger state hash

## Description

GAP-027 decided to adopt the loop's step hash as the ledger's state hash. The prototype cut the ledger cost from about 85 microseconds to about 0.5 per frame. Not yet in the code.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Acceptance criteria

- [x] The ledger's state hash is the loop's step hash, FORMAT_VERSION is bumped, and the layout doc is updated.
- [x] The TASK-023 fault score stays at 20 of 20.
- [x] The trace and hash equality tests are updated with a recorded reason, not weakened.

## Resolution

Done in commit `ae99341` on branch `task/task-037-ep21` (from `origin/main`). Not pushed.

- **The state hash is the loop's step hash.** `run_with_ledger` (`crates/scene/fault_ledger.blood`) and `tw_run`
  (`crates/scene/two_writer.blood`) copy the `Hash` that `step_into` returns into the frame fact. The ledger no longer
  hashes the positions again. The value covers the tick, the entity count, and each entity's position and velocity,
  so it differs from the version 2 value for the same run.
- **FORMAT_VERSION is 3** (`crates/ledger/lib.blood`). The pinned assertion in `chain_tests.blood` moved from 2 to 3,
  with the reason in the test. `docs/engine/FRAME-LEDGER.md` has the new state-hash row and a section for version 3.
- **Verification.** `first_state_mismatch` (`crates/ledger/verify.blood`) checks each frame's state hash against a
  reference, and names the first frame that differs or is missing. Tests in `chain_tests.blood` and `fault_tests.blood`
  check the ledger against the loop's trace, for the clean run and a faulty run.
- **Pinned values.** The loop is unchanged, so the trace digest in `hash_tests.blood` did not move, and nothing was
  weakened.
- **Fault score.** 20 of 20 under the unchanged procedure (`score_table`). The TASK-023 state-only procedure still names
  10 of 20.
- **Checks.** `blood test` uncached: ledger 15 of 15, phoebe 15 of 15, scene 34 of 34. `blood check` and `blood lint`
  clean on all three crates. `scripts/check.sh --fast` passes.

Not verified:
- `positions_of` in `fault_ledger.blood` is now unused by the scene. It is left for TASK-038, which edits that file.
- `positions_hash` still backs the volume measurement only.
- `docs/engine/LEDGER-FAULT-LOCALISATION.md` and GAP-021 still describe the positions-only state hash. They are not
  edited here.
- No timing was measured on this branch. The cost figures are from GAP-027.
