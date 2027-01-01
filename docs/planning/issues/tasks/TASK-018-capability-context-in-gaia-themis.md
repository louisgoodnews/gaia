---
id: TASK-018
type: task
title: "Capability context in gaia.themis"
status: done
resolution: completed
priority: high
story: STORY-008
milestone: MS-002
blocked_by: []
blocks: [TASK-020]
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-018: Capability context in gaia.themis

## Description

Implement the capability context type, so that a system's declared access is enforced by its context.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered in `crates/themis` (gaia.themis): a zero-size context `Ctx<R, W>` with `Reads<C>`/`Writes<C>` declarations; columns keep rows private, so only the context reaches them. Limits, recorded in the crate header: one read and one write component per context (Blood coherence), the public `Ctx.open` is not restricted (package-wide `priv`), and write exclusivity between systems is not enforced. An undeclared read is refused by `blood check`, with generic type-mismatch messages. Replay versus default hashes belong to TASK-020.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
