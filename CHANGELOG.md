# Changelog

Changes to gaia. Add an entry under `[Unreleased]` for each user-visible change.

## [Unreleased]

### Fixed

- Close BUG-005. Pull request 18 already requires Vulkan 1.3 on the loader, the instance request, and the physical device. NVIDIA on Arch stays GAP-004.
- Close BUG-006. Pull request 19 already refuses out-of-range public World component writes without mutating state.
- Close BUG-001. Pull request 15 already protects the engine contract, gate paths, and renamed files in the merge gate.
- Ledger appends reject nonconsecutive frames and verification rejects malformed sealed batches.
- Cover equal-write-count value replacement in the two-writer ledger fault fixture (STORY-022).
- Return no records for empty or reversed half-open ledger ranges.
- Keep unmerged worktree commits by checking exact PR head and ancestry; isolate worktree Git invocations and test fixtures from inherited hook variables.

### Added

- Milestone audits for M1, M2, M3, M8, and the project, judged at commit e6a60f0. They record that snapshot. They are not a claim about later commits.
- DEC-043 stops the next `gaia.evdev` call. `read`, `close`, and `bind` need a descriptor this package does not have. `std.sig` names no socket triple that must fail. This record adds no Blood code and does not open `/dev/input`.
- `gaia.evdev` calls `open` on `"/no/such/gaia/device"` with `O_RDONLY` and expects `ENOENT` (DEC-042). The test does not open `/dev/input`.
- DEC-042 chooses the next `gaia.evdev` slice: call `open` on `"/no/such/gaia/device"` with `O_RDONLY` and expect `ENOENT`. This record adds no Blood code and does not open `/dev/input`.
- `gaia.evdev` declares `open`, `read`, `close`, `socket`, and `bind` and calls none of them (DEC-041). No device is opened.
- DEC-041 chooses the next `gaia.evdev` slice: declare `open`, `read`, `close`, `socket`, and `bind`, and call none of them. This record adds no Blood code and opens no device.
- `gaia.evdev` refuses a bad path, an empty read buffer, and a netlink group other than 1 or 2 before any libc call (DEC-040). No device is opened.
- DEC-040 chooses the first `gaia.evdev` slice. It will refuse a bad path, an empty read buffer, and a netlink group other than 1 or 2 before any libc call. This record adds no Blood code and opens no device.
- DEC-039 and ADR 0016 name the gamepad host service `gaia.evdev`. The closed symbol list is `open`, `read`, `close`, `socket`, and `bind`. This record grants no `ffi` field and opens no device. `gaia.theia` stays `caps: []`.
- DEC-038 and ADR 0015 name the gamepad host service as a later package. This record grants no libc symbol and opens no device. `gaia.theia` stays `caps: []`. `gaia.transport` is not that service.
- DEC-037 stops the next Wayland slice. `wl_surface.preferred_buffer_scale` does not change the first buffer. The pool send stays blocked because a hermetic test cannot call `sendmsg`. No window is opened.
- `gaia.theia` decodes `wl_shm.format` (DEC-036). The opcode is handwritten. The body is one uint. The tests do not call `sendmsg`. A window is not opened.
- DEC-036 chooses the next Wayland slice: decode `wl_shm.format` as a byte fixture. The opcode is handwritten. The body is one uint. The tests do not call `sendmsg`. No window is opened.
- `gaia.theia` decodes `wl_display.delete_id` (DEC-035). The opcode is handwritten. The body is one uint. The tests do not call `sendmsg`. A window is not opened.
- DEC-035 chooses the next Wayland slice: decode `wl_display.delete_id` as a byte fixture. The opcode is handwritten. The body is one uint. The tests do not call `sendmsg`. No window is opened.
- `gaia.theia` decodes `wl_buffer.release` (DEC-034). The opcode is handwritten. The body is empty. The tests do not call `sendmsg`. A window is not opened.
- DEC-034 chooses the next Wayland slice: decode `wl_buffer.release` as a byte fixture. The opcode is handwritten. The body is empty. The tests do not call `sendmsg`. No window is opened.
- `gaia.theia` encodes `wl_surface.frame` (DEC-033). The opcode is handwritten. The completion event is `wl_callback.done`, which is already decoded. The tests compare the message with a hand-written byte fixture. The tests do not call `sendmsg`. A window is not opened.
- DEC-033 chooses the next Wayland slice: encode `wl_surface.frame` as a byte fixture. The opcode is handwritten. The completion event is `wl_callback.done`, which is already decoded. The tests do not call `sendmsg`. No window is opened.
- `gaia.theia` encodes `wl_display.sync` and decodes `wl_callback.done` (DEC-032). The opcodes are handwritten. The tests compare the messages with hand-written byte fixtures. The tests do not call `sendmsg`. A window is not opened.
- DEC-032 chooses the next Wayland slice: encode `wl_display.sync` and decode `wl_callback.done` as byte fixtures. The opcodes are handwritten. The tests do not call `sendmsg`. No window is opened.
- `gaia.theia` decodes `xdg_wm_base.ping` and encodes `xdg_wm_base.pong` (DEC-031). The tests compare the messages with hand-written byte fixtures. The tests do not call `sendmsg`. A window is not opened.
- DEC-031 chooses the next Wayland slice: decode `xdg_wm_base.ping` and encode `xdg_wm_base.pong` as byte fixtures. The tests do not call `sendmsg`. No window is opened.
- `pool_send` holds the `create_pool` bytes and the pool descriptor as separate fields (DEC-030). An empty payload is refused before any host call. The test does not call `sendmsg`. A window is not opened.
- DEC-030 chooses the next Wayland slice: `pool_send` holds the `create_pool` bytes and the pool descriptor as separate fields. An empty payload is refused before any host call. The test does not call `sendmsg`. No window is opened.
- `pool_fd` returns the pool descriptor and does not close it (ADR 0014). The app depends on `gaia.transport` with `allow_ffi: true` and gains no `ffi` block. An app test holds that int beside the `create_pool` bytes. The test does not call `sendmsg`. A window is not opened.
- DEC-029 and ADR 0014 let package `gaia` depend on `gaia.transport` with `allow_ffi: true`. The app gains no `ffi` block and no libc symbol. The getter waits. No window is opened.
- DEC-028 chooses the next Wayland slice: `pool_fd` returns the pool descriptor and does not close it. An app test holds that int beside the `create_pool` bytes. The test does not call `sendmsg`. No window is opened.
- `gaia.transport` sends caller bytes and one `SCM_RIGHTS` descriptor in one `sendmsg` (DEC-027). An empty payload is refused before `sendmsg`. The test does not call `sendmsg`. A window is not opened.
- DEC-027 chooses the next Wayland slice: `gaia.transport` sends caller bytes and one `SCM_RIGHTS` descriptor in one `sendmsg`. The test does not call `sendmsg`. No window is opened.
- `gaia.theia` emits `xdg_surface.ack_configure`, `wl_surface.attach` at (0, 0), `wl_surface.damage_buffer`, and `wl_surface.commit` as one byte fixture (DEC-026). A window is not opened.
- DEC-026 chooses the next Wayland slice: one function emits `xdg_surface.ack_configure`, `wl_surface.attach` at (0, 0), `wl_surface.damage_buffer`, and `wl_surface.commit` as one byte fixture. No window is opened.
- `gaia.theia` encodes `wl_surface.damage_buffer` (DEC-025). The test compares the message with a hand-written byte fixture. `wl_surface.damage` is not encoded. A window is not opened.
- DEC-025 chooses the next Wayland slice: encode `wl_surface.damage_buffer` as a byte fixture. `wl_surface.damage` is not encoded. No window is opened.
- `gaia.theia` reads a Wayland array and decodes `xdg_toplevel.configure` (DEC-024). The tests use hand-written bodies, including a zero dimension and an empty state array. A window is not opened.
- DEC-024 chooses the next Wayland slice: add an array reader and decode `xdg_toplevel.configure` as a byte fixture. No window is opened and no damage request is added.
- `gaia.theia` adds `push_int` and encodes `wl_shm.create_pool`, `wl_shm_pool.create_buffer`, and `wl_surface.attach` (DEC-023). The pool file descriptor stays out of the body. The tests compare each message with a hand-written byte fixture. A window is not opened.
- DEC-023 chooses the next Wayland slice: add `push_int` and encode `wl_shm.create_pool`, `wl_shm_pool.create_buffer`, and `wl_surface.attach` as byte fixtures. The pool file descriptor stays out of the body. No window is opened.
- `gaia.theia` decodes `xdg_surface.configure` and encodes `xdg_surface.ack_configure` (DEC-022). The tests compare the message with a hand-written byte fixture. A window is not opened.
- DEC-022 chooses the next Wayland slice: decode `xdg_surface.configure` and encode `xdg_surface.ack_configure` as byte fixtures. No window is opened and no integer writer is added.
- `gaia.theia` encodes `wl_registry.bind`, `wl_compositor.create_surface`, `xdg_wm_base.get_xdg_surface`, `xdg_surface.get_toplevel`, and the empty `wl_surface.commit` (DEC-021). The tests compare each message with a hand-written byte fixture. A window is not opened.
- DEC-021 chooses the next Wayland slice: encode `wl_registry.bind`, `wl_compositor.create_surface`, `xdg_wm_base.get_xdg_surface`, `xdg_surface.get_toplevel`, and the empty `wl_surface.commit` as byte fixtures. No window is opened and no generated binding is added.
- `gaia.transport` can send one SCM_RIGHTS descriptor on a display socket (ADR 0012). The live round trip is not in this change.
- `gaia.transport` maps a shared-memory pool it creates and a read-only keymap of a caller-owned descriptor (ADR 0012). The bytes are not parsed.
- `gaia.transport` connects a Unix stream to a caller-supplied display path, reads and writes that socket, and closes ancillary descriptors (ADR 0012, ADR 0013). Mapping is not in this change. GAP-033 stays open.
- ADR 0013 and DEC-020 add `memmove` to the `gaia.transport` grant, and only as a zero-length call that returns a caller buffer's address. ADR 0012's other symbols and its ban on `dlopen` are unchanged. No socket code lands in this change.
- ADR 0012 and DEC-019 name `gaia.transport` as the closed libc grant for the Wayland display socket, file-descriptor passing, and two maps. `gaia.theia` stays `caps: []` and does not depend on it. No socket is opened. GAP-032 and the Vulkan loader grant are unchanged.
- Snapshot and restore of a `gaia.phoebe` world, the rollback slice of STORY-034. A snapshot stores the step count, positions, and velocities. Restore writes those three back and leaves the digests empty. The Merkle root and the whole-world hash are unchanged.
- Off-path chunked Merkle root and one-pass bisection in `gaia.phoebe` (STORY-034, DEC-017). The root sits beside `hash_world_into` and is not the step hash. The whole-world hash is unchanged.
- Event-stream determinism and the zero-alloc budget (TASK-048): one thousand `EventStream` frames emit, canonicalize, read a frozen slice, and end with no heap allocation after the stream is created. The same causal facts and summaries seal to equal `causal_hash` bytes in either push order, across a short chain. Frames that differ only in `cost_ns` and `budget_ns` keep that hash, and `verify_causal_chain` stays intact. The hash input is unchanged.
- Causal lineage query (TASK-046): `gaia.ledger` `find_fact`, `lineage_of`, `frame_lineage`, and `first_causal_divergence`, and the versioned `gaia.protocol` command `query_lineage`. An agent with the `read_frames` right reads one link of a stored parent chain, root first, or one sealed frame when `fact_id` is 0. The response includes that frame's state hash. `cost_ns` and `budget_ns` are not part of the lookup. Format 3 is unchanged.
- Dirty-chunk reactive rules in `gaia.scene` (TASK-047, ADR 0011 Proposal C): a rule is data, a chunk predicate plus an output stage. The evaluator walks dirty chunk ids ascending, then trigger `fact_id` ascending, then `rule_id` ascending, and emits a derived fact whose `causal_parent` is the trigger and whose stage is `STAGE_REACTIVE` (3). Registration order is not a key. There is no callback and no re-entrant walk. `append_derived` calls `push_causal_fact` unchanged. The M2 replay path is not on this walk.
- Causal fact stream in `gaia.ledger` (TASK-045, ADR 0011): `CausalLedger` records a `fact_id` from `gaia.region.derive_fact_id` and an optional `causal_parent`, plus a dispatch summary (event count, consumers, typed outcome, `error_count`). `cost_ns` and `budget_ns` stay on the summary and out of the BLAKE3 input. The format-3 batch ledger is unchanged. Lineage queries stay with TASK-046.
- Manifest event-stream rules (TASK-044): `tools/manifest` accepts `observed_reads`, `priority`, `namespace_id`, and `system_id`, and rejects an undeclared `EventStream<T>` read or write, a malformed stream token, a priority field that is not a non-negative whole number, and an equal priority with no distinct `(namespace_id, system_id)` tie-break. `gaia.themis` `EventCtx`, `gaia.ledger`, and `query_lineage` are unchanged.
- `gaia.region` event streams (TASK-043, ADR 0011): typed append-only `EventStream<T>` buffers. `emit` appends a plain-data envelope and returns a deterministic non-zero `fact_id`. `canonicalize` sorts in place by `(frame, namespace_id, system_id, sequence)`. `freeze_stream` lends a read-only `FrozenStream<T>`. `Frame` resets in O(1) at `end_frame`; `Persistent` keeps its entries. `OverflowPolicy.Error` fails when the buffer is full or has zero capacity; `RingDrop` overwrites the oldest slot. No heap allocation after the stream is created, and no listener callback.
- `gaia.atlas`: the gpak version-0 reader and writer, and `gaia inspect`, which prints a pack's index as text or JSON (TASK-014).
- Evdev gamepad records and hot-plug in `crates/theia`: parsers for Linux `input_event` bytes and for kernel uevent or libudev monitor messages, and a slot table that adds and removes pads without restarting (TASK-009). The package does not open `/dev/input` or a netlink socket.
- Event stream contract (TASK-042, ADR 0011, DEC-013): typed plain-data `EventStream<T>` payloads, `Frame` and `Persistent` lifetimes, bounded capacity (`OverflowPolicy.Error` or `RingDrop`), tie-break (`namespace_id`, `system_id`, `sequence`), and dynamic `subscribe`/`dispatch` kept at the cold edges. Specified in `docs/engine/CONTRACT.md`, `docs/engine/SYSTEM-MANIFEST.md`, and `docs/engine/FRAME-LEDGER.md`.
- `docs/engine/shader-ir.md`: the shader IR text syntax and the vertex, fragment, and compute subset, with three example shaders (TASK-010). Mesh-shader syntax stays deferred, and SPIR-V emission stays TASK-011.
- Wayland client bindings: `tools/wlgen` generates `crates/theia` from the vendored Wayland and wayland-protocols XML for xdg-shell, relative-pointer, pointer-constraints, `wl_seat` and `wl_keyboard` (TASK-007). The gate's `wayland` step checks the generated files are current.
- Store hot-path measurements for handle lookup, freeze, and region reset (TASK-030).
- The build-twice gate names an injected timestamp and passes a clean build (TASK-025).
- `docs/engine/gpak-v0.md`: the byte layout, index, raw codec and test vectors for gpak version 0 (TASK-012).
- The fault query's no-system path is tested: a frame whose state differs while every system digest matches is returned with no system named (TASK-035).
- M2 (Replay), first wave: the capability context `gaia.themis` (TASK-018), the fixed-step loop and input log `gaia.phoebe` (TASK-019), the frame ledger `gaia.ledger` with its format doc (TASK-022), the system manifest format and checker with a `manifests` gate step (TASK-021), and deterministic ordering for collections in `gaia.core` (TASK-024).
- `docs/vision/VISION.md`: the proposed vision for Gaia, a 3D game engine written in Blood, with its
  architecture sketch, proposed approaches, risks, research basis and milestones.
- The Blood workspace: the `gaia` app (`app/`) and the `gaia.core` library (`crates/core/`), with tests.
- `docs/rules/blood.md`, the rules for Blood code, and ADR 0001 and DEC-001 for the change to Blood.
- `crates/core/fixed.blood`: Q32.32 fixed-point numbers (add, sub, neg, mul, div, sqrt) with typed overflow,
  division-by-zero and negative-root failures, tested against a reference model (TASK-002).
- `crates/core/trig.blood` and the generated `trig_table.blood`: sine and cosine of a turn in 4096 integer steps, from an
  exact table that `scripts/trig/gen_trig.py` generates and the gate checks (TASK-003).
- `crates/core` BLAKE3-256: the compression function, the chunk, tree and root logic, and the official test vectors (TASK-013).
- The gate's `deps` step: every package dependency must be a Gaia package in the workspace (ADR 0002, TASK-015).
- `docs/vision/VISION.md` section 3.1: each Blood feature has a checked status and source (TASK-016). Refinement types
  and the ownership-checker gaps claim are corrected.
- Baseline scene and benchmarks in `crates/core` (TASK-017). Frame times for fixed point and raw `i64` are recorded in vision section 3.1.
- Vulkan bindings: `tools/vkgen` generates `crates/prometheus` from the vendored `vk.xml`, with a runtime loader and tests (TASK-005). The gate's `vk` step checks the generated files are current.
- Vulkan smoke test (TASK-006, lavapipe): a validated instance, a device and a graphics queue, and their destruction. The generator's subset now covers device creation and device properties.
- `docs/engine/CONTRACT.md`, the engine contract that binds agents to the approved technical decisions:
  platform, dependencies, numerics, graphics, input, shaders, assets, determinism and naming.
- ADRs 0002 to 0007 and DEC-002 to DEC-007: every dependency is Gaia code; Q32.32 fixed-point simulation; Vulkan
  through owned bindings; Wayland and evdev input; a Gaia shader IR compiled to SPIR-V; the `.gpak` container.
- Planning items for the engine: milestones MS-001 to MS-007, epics, stories and tasks, starting with M1 (MS-001)
  and M2 (MS-002).

### Fixed

<<<<<<< HEAD
- Require Vulkan 1.3 in the validated smoke test, including the loader and physical-device versions (BUG-005).
=======
- Reject out-of-range public World component writes without mutating state (BUG-006).
>>>>>>> origin/main

### Changed

- M1 (Decide) is done (MS-001). ADR 0005 (Wayland and evdev input) and ADR 0006 (gaia shader path) are rescheduled
  to M5, Render. ADR 0007 (gpak container) is rescheduled to M4, Build.
- The planning tool accepts `done` as a milestone status.
- The fixed-point scene step checks its range once, when the scene is built, and runs an unchecked loop when every
  value is in range. It is about 35 percent faster on this container (TASK-026). Other scenes keep the checked path.
- `docs/vision/VISION.md`: Arch Linux is the first platform. Policies added for dependency sovereignty, agentic-first
  development and Titan naming. Proposed approaches 6.9 to 6.13 added, with the novelty labels corrected for 6.1 and 6.3.
- The local gate runs `blood lint`, `blood check`, `blood test` (debug and release) and a debug
  `blood build` in place of the Cargo steps. The changed-file check runs the Blood commands over the
  changed files.
- The source checks apply to `.blood` files: the 150-line limit, a `//` comment at the top of each file,
  and a `///` comment on each top-level item outside tests.
- The project name check reads the `package.blood` files.
- The rules, README, contributing guide, welcome page and agent build notes describe Blood.

### Fixed

- Protected engine contracts, gate tooling, hooks and renamed paths in the merge gate.

### Removed

- The Rust scaffolding from the template: Cargo manifests and lock file, the toolchain and rustfmt files,
  `src/`, `tests/`, `benches/`, `examples/`, the `cli`, `logging` and `debugging` crates, and the
  per-item pages under `docs/src/`.
- `docs/rules/rust.md`, the standard-crates prompt, the new-project guide and the item-page template.

### Fixed

- The fault-localisation notes no longer describe a Position-writer fallback. When a frame differs and no system digest does, the query returns that frame and names no system (GAP-026, TASK-036).
