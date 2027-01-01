---
id: STORY-028
type: story
title: "Rights model for agent commands"
status: done
resolution: completed
priority: medium
epic: EPIC-024
milestone: MS-008
blocked_by: [EPIC-022]
blocks: []
relates_to: [EPIC-024]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-028: Rights model for agent commands

## Summary

Declared agent rights and the refusal of commands outside them.

## Acceptance criteria

- [x] Each agent's rights are declared, and the protocol reads them before any command runs.
- [x] A command outside an agent's rights is refused, with a test for each command.
- [x] A refused command changes nothing in the scene.

## Notes

- Rights format: a typed value in `crates/protocol/rights.blood`, not a schema or file. `Rights` holds one bool per command
  (`banner`, `list_systems`, `step`, `read_frames`), and `Command` names the commands. A session holds one agent's rights:
  `Session.new(rights)` in `crates/protocol/session.blood`. Each declared agent is a constructor: `Rights.none()` (no command),
  `Rights.observer()` (banner, list_systems, read_frames; not step) and `Rights.operator()` (every command).
  `Rights.permits(r, c)` reads the flag for a command.
- The protocol reads the rights first in `handle` (`crates/protocol/dispatch.blood`), before the version check and before any command
  runs. A command whose flag is false is refused with `Refusal.NotPermitted { command }`, a new variant of `Refusal`
  (`crates/protocol/envelope.blood`). Commands and schemas are unchanged, so no version bump and no lock change.
- Refusal tests, each with a session that holds every right but the one tested, in `crates/protocol/rights_refusal_tests.blood`:
  `banner` (`a banner request is refused as not permitted when the session lacks the banner right`), `list_systems`, `step` and
  `read_frames`, each refused with `NotPermitted` naming that command. `rights_tests.blood` checks each declared agent's flags and that
  `Rights.none()` permits no command.
- Nothing changes on refusal: `a refused step changes nothing in the scene` runs a five-frame step under rights without `step`, then
  checks the step count is 0, the ledger has no facts or records, and the world equals a fresh `gaia.scene.start_world()` at every
  entity's position and velocity. A permitted five-frame step on the same checks gives step count 5, five facts, and a world that differs
  from the fresh one, so the comparison can fail.
- Evidence the refusal tests can fail: with the `Rights.permits` check disabled, five of the refusal tests failed (banner, list_systems,
  read_frames, step and the unchanged-scene test); the check was restored and the suite passed (24 of 24 in `crates/protocol`).
- Existing command tests (`dispatch_tests`, `list_systems_tests`, `read_frames_tests`, `step_tests`) now open their session with
  `Rights.operator()`. Their assertions, the pinned hashes and the scene's fault tests are unchanged.
- The gate's schema check does not cover the rights, because they are not in a schema or a file. If they move to a file, the gate
  should cover them.

