---
id: MS-002
type: milestone
title: "M2: Replay"
status: active
target_date: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
created: 2027-01-01
updated: 2027-01-01
---
# MS-002: M2: Replay

## Goal

A scripted scene runs under the default and replay contexts with matching hashes, and every system is checked against its manifest.

## Exit criteria

- [x] Default and replay contexts produce matching per-step hashes on the M2 scene.
- [x] Five seeded manifest violations are caught; five clean systems raise no alarm.
- [x] A fixed scripted query procedure, which sees only the frame ledger's query interface and makes at most five
  calls per fault, names the correct system and frame in at least 18 of the 20 injected faults. The procedure and
  the fault table are fixed before the score is taken.

## Out of scope

- Rendering, storage optimisation and networking.

## Risks

- The ledger's volume cost may exceed the 5% budget.
