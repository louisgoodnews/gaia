---
id: GAP-025
type: gap
title: "Per-component digests are untested with two writers on one component"
status: accepted
resolution: accepted
priority: high
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-021, GAP-003, TASK-028]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-025: Per-component digests are untested with two writers on one component

## Current state

Option C (ledger format version 2) takes digests per component. That is correct for the M2 scene only because each component has one writer. A component with two writers would attribute a fault wrongly, and this has not been tested.

## Desired state

Either a test and an attribution rule that handles two writers on one component, or a recorded limit that the format cannot handle it.

## Decision

Decided by an agent, on the project owner's standing acceptance of agent recommendations. This gap records the decision only; nothing is implemented here.

### Option C's per-component digest is not correct with two writers on one component as it stands. The attribution rule must be per system, taken at each system's boundary.

The M2 scene has one writer per component today, so option C's result (20 of 20) holds for it. Velocity is written only by the kick system (`write_velocity` in `crates/scene/kick.blood`); Position only by the motion system (`write_position` in `crates/scene/motion.blood`). The only other writes are the test-only fault injectors in `crates/scene/fault_inject.blood`.

The prototype (`proto/task-028-c-system-digest`, `crates/scene/fault_ledger.blood`) takes each component's digest once per frame, after both systems have run, and pairs `take_velocity_digest` with the kick system and `take_position_digest` with the motion system by a fixed table. With two writers on one component, the frame-end digest is one number for both writers. The ledger would name the paired system whichever writer changed. That is misattribution.

**Attribution rule.** A digest belongs to the system that took it. The world's component digest is taken and reset at the end of each system, in step order, and the ledger records, for each system, the digest of the values that system wrote to each component it declares. In a differing frame, the query names the first system in step order whose own digest differs from the reference. A system whose writes are unchanged is not named, even if it wrote a component that a later system also wrote.

**Why this rule.** Upstream systems run first. A fault in an upstream system changes that system's own digest, so it is named first. A fault in a downstream system leaves the upstream digests equal and changes only its own. A fault that replaces a value rather than adding a write is seen in the digest of the system that wrote it.

### Test

A test is needed before format version 2 is implemented, because the rule is not enforced by the type system or by the present code. A throwaway test was run on a scratch copy of `proto/task-028-c-system-digest` (`crates/phoebe/two_writer_tests.blood`, not committed). Three tests, all pass:

- A frame-end digest of one component detects a change by the second writer, but it is one number and does not say which writer. This is the misattribution above.
- With a take after each writer, the first writer's digest is unchanged when only the second writer's value differs, and the second writer's digest differs.
- With a take after each writer, when the second writer overwrites the first writer's value in the same entity, the second writer's digest differs and the first's does not.

The test was cheap. It is not committed to the repository.

### Consequences for the prototype

- The fault harness writes Velocity after the kick system (`offset_velocity` in `fault_inject.blood`). Within the kick step, that is a second writer on the same component. The prototype's 20 of 20 holds because the take happens after the kick step, so the fault is counted under kick. A take after each system gives the same result, and it is the rule the format must keep.
- The loop's single system closure runs all systems in one call, so the system boundaries are the scene's responsibility today. The engine must own them for the rule to hold for other scenes.

### What remains unverified

- The two-writer tests run on the prototype's world, not on the main tree. The main tree has no digests.
- The 64-bit fold `(h ^ i ^ v) * prime` has not been tested for collisions between writes in different orders. It is not a cryptographic check.
- The value-replacing fault (argued for C over B-count in TASK-028) was not run on a two-writer scene.
- No test of a system that reads a component it does not write in the same frame was run. The rule names the upstream system first, but that was argued, not measured.

### Follow-up work

- Replace the fixed pairing in the prototype's `fault_ledger.blood` with a per-(system, component) digest, taken at each system's end, driven by the manifests (`crates/scene/kick.manifest`, `motion.manifest`).
- Add the two-writer test to the format version 2 branch, as a permanent test, before the digest is merged.
- Add a scene with two writers on one component, and check the fault query names the correct writer for faults injected into each.
