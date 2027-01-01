---
id: GAP-030
type: gap
title: "Should the ledger cap the systems per frame at four?"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: EPIC-021
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-038, TASK-041]
duplicate_of: null
references: [docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-030: Should the ledger cap the systems per frame at four?

## Current state

TASK-038 stores each frame's systems inline, as a fixed array of MAX_FRAME_SYSTEMS = 4. with_system traps on a fifth system. The scene has two systems, and the ledger documentation expects at most three, so nothing hits the cap today. The cap is a new hard limit that the earlier design did not have.

## Desired state

A recorded decision: keep the cap at four, raise it to a stated number, or remove it (for example, run-owned storage for systems as well as records, as TASK-041 does for records). The decision must say what a scene with more systems than the cap does, and whether the record bytes change.

## Decision

**Keep the cap at four (`MAX_FRAME_SYSTEMS` = 4) for now, and do not raise it to a new number.** The record bytes and `FORMAT_VERSION` (3) do not change, and no allocation count changes. Removing the cap (option 3) is the right later step, but it belongs with TASK-041, which changes the same `Record`, `read_frame` and `records_in_range` code, so it is not done here.

**The three options**

| Option | Record bytes and FORMAT_VERSION | Allocations | Risk |
|---|---|---|---|
| 1. Keep the cap at four | Unchanged | Unchanged (`LEDGER_RUN_ALLOCS` stays 141) | A fifth system traps. Low today: the scene has two systems. |
| 2. Raise to a number N | Unchanged for any frame of N or fewer systems (the encoding writes the count, then each fact) | Unchanged. Each `FrameFact` grows by 32 bytes per slot (`SystemFact` is 32 bytes with padding), and `with_system` copies the whole fact, so the copy cost grows with N. | No N can be justified: the vision states no systems-per-frame figure, and the scene has two systems (three in the two-writer test scene). Picking N would be a guess. |
| 3. Remove the cap: store systems in run-owned flat storage, as TASK-041 does for records | Unchanged if the encoding is kept | Depends on the design. Reserved capacity keeps the setup count; growth would add allocations. | Large change to `FrameFact`, `system_at` and the record layout. It overlaps TASK-041 and would conflict with it if done now. |

**What a scene with more than four systems does today.** `with_system` asserts `system_count < MAX_FRAME_SYSTEMS` and traps when a fifth system is added. The trap is an abort, not a typed failure. It fires in the scene's frame builder (`frame_fact` in `crates/scene/fault_ledger.blood`) after that frame's systems have already run, so the run stops part-way through. The scene's system list is `frame_order()` in `crates/scene/scene.blood`, a hand-built list of two ids. A scene would reach the trap only by growing that list to five or more.

**Correction to the premise.** GAP-030 says the ledger documentation expects at most three systems. `docs/engine/FRAME-LEDGER.md` states no bound. The only mention of the count is the comment on `MAX_FRAME_SYSTEMS` in `crates/ledger/record.blood`, which says the scene runs "two or three". The vision (`docs/vision/VISION.md`) gives no systems-per-frame number either.

**Reasons**

- Option 1 keeps every stored byte and the pinned `FORMAT_VERSION` 3, and it adds no allocation or copy cost.
- Nothing in the vision or the scene supports a number other than four. Four is already more than the two systems the scene runs and the three the two-writer test scene runs.
- Option 2 adds inline size and copy cost for no stated need, and does not remove the trap, only moves it.
- Option 3 is the only option that removes the trap, but it is a storage change that TASK-041 is already making.

**Evidence.** Read from the code on branch `task/gap-030-cap`: `crates/ledger/record.blood` (the constant, `FrameFact`, `new_frame`, `with_system`, `system_at`), `crates/ledger/encode.blood` (`put_frame` writes the count and each fact), `crates/scene/scene.blood` (`frame_order`), `crates/scene/fault_ledger.blood` and `crates/scene/two_writer.blood` (the frame builders), and `docs/engine/FRAME-LEDGER.md`. `crates/ledger/lib.blood` gives `FORMAT_VERSION` 3. Nothing was built or run for this decision. No code or tests changed.

**Unverified**

- The trap is read from `assert` in `with_system`. I did not run a five-system scene to see the abort, and I did not check `blood guide traps` for how an assert failure is reported.
- The copy cost of option 2 is reasoned from the struct size, not measured. No option was chosen that needs measurement.
- TASK-041's branch was not read. Its status in the planning file is `ready`, with no code on this branch.

**Follow-up**

- Check the count before a run starts, not in the frame builder: have the scene fail with a typed error when `frame_order()` has more than `MAX_FRAME_SYSTEMS` entries, so a longer list stops before any frame runs. This changes code and needs its own issue.
- Add the cap and its reason to `docs/engine/FRAME-LEDGER.md`, which currently states no system bound. This changes docs and needs its own issue.
- When a scene needs more than four systems, or when TASK-041 lands, decide option 3 in that change.
- Correct the comment in `crates/ledger/record.blood` if the scene's system count changes.
