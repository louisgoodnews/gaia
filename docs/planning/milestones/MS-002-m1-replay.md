---
id: MS-002
type: milestone
title: "M1: Replay"
status: planned
target_date: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
created: 2027-01-01
updated: 2027-01-01
---
# MS-002: M1: Replay

## Goal

A scripted scene runs under the default and replay contexts with matching hashes, and every system is checked against its manifest.

## Exit criteria

- [ ] Default and replay contexts produce matching per-step hashes on the M1 scene.
- [ ] Five seeded manifest violations are caught; five clean systems raise no alarm.
- [ ] An agent names the correct system and frame in at least 18 of 20 injected faults.

## Out of scope

- Rendering, storage optimisation and networking.

## Risks

- The ledger's volume cost may exceed the 5% budget.
