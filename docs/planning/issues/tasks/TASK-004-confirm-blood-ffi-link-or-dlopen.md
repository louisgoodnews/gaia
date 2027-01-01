---
id: TASK-004
type: task
title: "Confirm Blood FFI: link or dlopen"
status: done
resolution: completed
priority: high
story: STORY-002
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0004-vulkan-through-owned-bindings.md, docs/adr/0010-runtime-vulkan-loader.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-004: Confirm Blood FFI: link or dlopen

## Description

Build a probe that links libvulkan.so.1 through extern service and Link entries, and a second probe that uses dlopen through std. Record which works for the loader, and update ADR 0004.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Linking `libvulkan` by name fails in this sandbox. Runtime loading works: `dlopen`/`dlsym` from libc, then an `@indirect` call inside `std.Unsafe` returned VK_SUCCESS and API 1.3. ADR 0004 now uses the runtime route. Probe in the scratchpad, not committed.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
