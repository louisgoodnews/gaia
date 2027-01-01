---
id: TASK-021
type: task
title: "System manifests checked in CI"
status: done
resolution: completed
priority: high
story: STORY-009
milestone: MS-002
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/engine/CONTRACT.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-021: System manifests checked in CI

## Description

Give each system a manifest with its reads, writes, budget and determinism class. CI checks them and catches five seeded violations, with no alarm on five clean systems.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered: per-system `.manifest` files (format in `docs/engine/SYSTEM-MANIFEST.md`), the `tools/manifest` checker (gaia.manifest), and the `manifests` gate step. Five seeded violations are caught and five clean systems raise no alarm, tested against fixtures under `tools/manifest/fixtures`. Limits: `observed_writes` is written by hand, reads are not checked, budgets are not yet measured, and the gate reads two repository manifests (`crates/scene/motion.manifest` and `crates/scene/kick.manifest`, step `manifests` in `scripts/ci/ci.py`), which pass with 0 violations (GAP-028).

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
