---
id: GAP-026
type: gap
title: "Should the ledger fall back to the position writer when no digest differs?"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: EPIC-009
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-021, TASK-023, STORY-022]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-026: Should the ledger fall back to the position writer when no digest differs?

## Current state

GAP-021 and STORY-022 record a fallback to the position writer when no system digest differs. TASK-023 removed that fallback: the query now names no system in that case. The 20 faults never triggered it, so the score is unaffected, but the decision record still describes the fallback.

## Desired state

One decision: keep or drop the fallback, with the reason, and the decision record updated to match the code.

## Decision

**Drop the fallback.** A query that finds a differing frame but no differing system digest names no system. It does not name the Position writer. This is the behaviour already in `localise` (`crates/scene/fault_query.blood`) and in section 5 of `docs/engine/FAULT-PROCEDURE.md`. The decision records it and does not change code.

### What the procedure returns in that case

`localise` returns the first differing frame, `system: None`, and `calls: 3`. The agent sees "frame N changed, and no system's writes account for it". That is information, and it is not a guess.

### Reasons

1. **The fallback covers a case the scene cannot produce.** Each injected fault writes through the world's set operations inside the step of the system that owns it, before that system closes its digest (`crates/scene/fault_inject.blood`). Any write that changes the state therefore changes that system's digest. The stuck fault is the closest case: it writes the pre-step position after motion has written the moved one. The digest folds both writes, so it still differs from the clean run. An entity that is missing is not written, and the state does not change either. `clean_fault` never lands. So no fault in the 20-fault table, or in the clean run, reaches "state differs, no digest differs".
2. **The fallback was a workaround for the earlier formats.** Options B and C in `LEDGER-FAULT-LOCALISATION.md` both specified a Position fallback. For B-bitset, the fallback was what named the motion faults, because motion faults leave the bit set unchanged (17 of 20 without it, per that note). Option C gives each system its own digest, so motion's faults are named by motion's own digest, and the fallback is not needed to name them.
3. **A fallback would give a wrong answer that looks right.** If a write outside every system ever changed the state, the fallback would name motion. That is a confident wrong attribution. It would also score as correct on any motion fault, so it could hide an accounting gap. The honest answer is "changed, unattributed", which tells an agent to look for a write that the systems do not record.
4. **The ledger query has no fallback to drop.** `crates/ledger/query.blood` does not name systems or components at all. The only fallback is in the scene's procedure, so this decision concerns `localise` alone.

### Evidence

- Code read: `crates/scene/fault_query.blood` (`localise` has no writer fallback; `localise_by_state`, the TASK-023 comparison, keeps the Position writer on purpose), `crates/scene/fault_inject.blood`, `crates/scene/fault_ledger.blood`, `crates/scene/fault_model.blood`, `crates/ledger/query.blood`.
- `crates/scene/fault_tests.blood`, test "the per-system digest query names 20 of the 20 faults": it asserts `correct == 20`, no missed faults and at most 5 calls. So every fault is named with a system and none reaches the no-system path.
- `scripts/check.sh --fast` passed on this worktree before the planning change (test stage 274.5 s, all stages passed).

### What is unverified

- No test covers the no-system path: a frame whose state differs while no listed digest does. The behaviour is read from the code, not run.
- No test covers a missing reference frame. In that case `changed_system` names the first listed system (`first_listed`, which is kick in this scene). That is a guess of the same kind, and it is not reachable in the scene, because the reference ledger holds every frame.
- A 64-bit digest could in principle match across two different value sequences. That would make a real fault look like "no digest differs". The chance is about 2^-64 per comparison, and it was not measured.
- No fault in the scene changes state without a write. That holds for the current fault model; a new fault kind that bypassed the write path would need this decision reopened.

### Follow-up

- `docs/planning/issues/gaps/GAP-021-*.md` (decision section 1) still says the query falls back "with the Position writer as fallback". Correct it to say no fallback.
- `docs/engine/LEDGER-FAULT-LOCALISATION.md` still describes the fallback at lines 64, 207–208 and 259. Correct these to match `localise`.
- `first_listed` in `crates/scene/fault_query.blood` names a system when the reference frame is missing. Change it to name none, to match section 5 of `FAULT-PROCEDURE.md`, and add a test. Not urgent, because the case is unreachable in the scene.
- Add a test for the no-system path, using a two-writer or synthetic ledger where one frame's state differs and no digest does.
