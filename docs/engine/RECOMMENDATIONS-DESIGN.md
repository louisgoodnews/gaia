# Design recommendations: GAP-006, GAP-007, GAP-011, GAP-012, GAP-013, GAP-016

Status: recommendations for the owner, who has said they accept each one without review. Nothing here is an ADR,
a DEC or a planning item. The gap files are updated from this document by someone else.

Scope: each section answers the question in its gap file, checks the evidence, and lists the follow-up work as a
plan, not as items. Blood is 0.0.24 (`workspace.blood` pins `toolchain: "0.0.24"`). Probes are in the session
scratchpad, outside the repository: `/tmp/claude-0/s/160481245375/scratchpad/` (`p7`, `p7w`, `p16`, `p16t`, `p16b`,
`bench`, `p13`). `blood-src` under the same folder is Blood's `pkg/` source, fetched by `blood pkg add gpu` in `p13`.

## Summary

| Gap | Recommendation (one line) | Depends on something not verified? |
|---|---|---|
| GAP-006 | Amend CONTRACT 11.1 so `gaia.core` may hold named foundation collections; no new Titan package. | No |
| GAP-007 | Fix now: tuple declarations (more than one read and write) and service-gated `Ctx.open`. Defer: write exclusivity (to the M3 scheduler, with a gate rule now) and routing through the store (M3, with a design given). | Partly: the gate-level residual risk of the service grant is closed by the checker, which is not built |
| GAP-011 | Extract observed writes and reads from the call graph and signatures, discover systems by signature, and take budgets from `blood bench` medians. | Partly: transitive call-graph walks are not verified |
| GAP-012 | Keep the whole-world hash for M2. Add a chunked Merkle root at M6, after a write-density measurement; design the M3 store so writes mark chunks dirty. | Partly: the M6 write density is not measured |
| GAP-013 | Define our own thin GPU layer over the owned Vulkan bindings as a Blood `service` with two layers. Do not wrap wgpu, or adopt `pkg/gpu`. | No |
| GAP-016 | Dispatch through a registered table of plain function values keyed by integer kind ids, with a named error for an unregistered pair. Trait-pair dispatch and a closed enum are refused or too rigid. | No |

---

## GAP-006: Which name should the ordered-collection package have?

**Question.** `crates/core/ordered_map.blood`, `ordered_hash.blood` and `ordered_chunks.blood` sit in `gaia.core` because
CONTRACT 11.1 requires a Titan package name and no Titan in the vision's module map fits. What name, or what rule?

**Recommendation.** Amend CONTRACT 11.1 (by ADR, as 11.1.2 requires) so that `gaia.core` may hold named foundation
collections, with no new package and no Titan. The rule text is in the reasons below.

**Reasons.**

- The vision's own escape hatch is a naming-rule change by ADR (vision 3.7: "a module that has no fitting Titan is not
  added until one is found or the naming rule is changed by an ADR"). Using it is allowed; inventing a Titan is not.
- No unused Titan fits. Of the twelve Titans in Hesiod's list, Crius (ram), Iapetus (mortality) and Rhea (flow) are
  unused by the module map, and none describes ordering. Mnemosyne (memory) is the nearest used one, but the three
  files are not storage: `ordered_chunks` is a merge rule for split work (vision 6.12), and `ordered_hash` is a content
  hash. Themis (law and order) is closest in meaning, but Themis already holds capability contexts and manifests, and
  folding ordering policy into it mixes two jobs.
- The collections are the base of the ordering policy. Putting them in a Titan package above `core` would make every
  module that hashes or iterates (phoebe, and later cronus, tethys) depend on that package. In `core` they add no edge.
- `std.OrderedMap` exists in Blood, but it keeps insertion order across removals (`blood guide std`, and the
  `std.OrderedMap` signatures in `share/skill/std.sig`). It does not meet `docs/engine/COLLECTIONS.md`, which needs key
  order, so the Gaia map stays.

**Proposed rule text (CONTRACT 11.3, new):** "`gaia.core` is the foundation package. It MAY hold a file with a data
structure or primitive that every module needs and that no Titan's job describes. The file's header names the vision
section that requires it, and its name starts with the kind it provides (for example `ordered_`). Such a file adds no
package and takes no Titan. Each is listed in the vision's module row for `gaia.core`, and each addition is recorded by
an ADR." Also change 11.2 to say: "A new package needs a Titan whose meaning fits its job; a data structure that does not
need its own package goes under 11.3."

**Evidence checked.** `docs/engine/CONTRACT.md` 11.1 and 11.2; vision 3.7 and the section 5 table; `docs/engine/COLLECTIONS.md`;
TASK-024; the three files in `crates/core` (headers and the `ordered_map` API); no module outside `crates/core` uses them
(`grep` over `crates`, `app`, `tools`). `blood guide std` and `~/.blood/default/share/skill/std.sig` for `std.OrderedMap`.

**Not verified.** Whether a future module needs the collections in a layer below `core` (a speculative case). Whether the
owner prefers a Titan to the amendment; Themis is the fallback if so, and would need its own ADR on scope.

**Risks.** `gaia.core` can become a catch-all. The 11.3 condition (vision section named, one kind per file, 150-line
limit per file from `docs/rules/blood.md`) is the guard. A reviewer must check it.

**Follow-up.**
- ADR recording the amendment of CONTRACT 11.1 and 11.2, and a new 11.3, with a DEC record (CONTRACT 1.4).
- Vision 3.7 and the `gaia.core` row of the section 5 table: name the foundation files.
- `docs/engine/COLLECTIONS.md`: replace "until then it stays in `gaia.core`" with a reference to the ADR.
- No code change. The gate's naming check (CONTRACT 11.1, script) must accept the foundation files; confirm it does.

---

## GAP-007: Gaia's capability context has four limits that need a decision

**Question.** `crates/themis` allows one read and one write component per context; `Ctx.open` is public; nothing checks write
exclusivity between systems; and not all access goes through the context. Which to fix now, and how?

**Recommendation.** Fix now: (1) several reads and writes per context, by nested tuple declarations; (2) restricted
construction, by a `needs` service that only the scheduler's root provides. Defer: (3) write exclusivity, to the M3
scheduler, with a cheap manifest rule added now; (4) routing through the store, to M3, with the design below.

**Reasons.**

- Limit 1 is a blocker for 6.1. The `motion` system takes two contexts today (`crates/scene/motion.blood`), which the
  vision does not allow for ("a system takes a capability context"). Blood's `overlapping_impl` rule refuses the
  per-system trait design that Themis's own header describes. Nested tuples avoid traits entirely.
- Limit 2 is a hole that is visible in the code today. `gaia.scene.kick_context()`, `motion_velocity_context()` and
  `motion_position_context()` are `pub` and return a context to any caller. `gaia.themis.Ctx.open` is `pub` for the same
  reason. Blood's `priv` is package-wide for bare names and field-scoped otherwise, so it cannot say "only the scheduler";
  a `needs` service can.
- Limit 3 is a property of the scheduler: it needs the declared write sets of all systems in a phase. It cannot be
  checked by the ownership checker, which the vision does not assume complete (vision 3.1). Building it now would build
  the scheduler early. A manifest rule (writes must be owned) gives the same guarantee at the gate, because `owns` already
  has exactly one owner per component (`duplicate-owner`).
- Limit 4 is the store. The gates the scene uses are free functions over `gaia.phoebe.World`, and the world's setters are
  `pub`: `blood --json show gaia.phoebe.World.set_position --callers --kind calls` lists a caller in the test package and
  in `crates/scene/fault_inject.blood`. `gaia.phoebe.integrate` (`systems.blood`) writes the world's fields directly. A
  fix needs the store's shape, which is M3.

**Design for the fixed items.**

1. *Several reads and writes.* The declaration is a nested tuple: `Ctx<(Reads<Velocity>, Reads<Position>), Nothing>`,
   and `Ctx<R, (Writes<Position>, Nothing)>` for writes. Each gate is generic over the receiver pattern, and there is one
   gate per position (`read_first`, `read_second`, and so on). Probe `p7` (reads) and `p7w` (writes) show:
   - a system declaring `(Reads<Velocity>, Reads<Position>)` reads both; `read_first` and `read_second` type-check;
   - `read_second(ctx)` with `ctx: Ctx<(Reads<Velocity>, Nothing), Nothing>` is refused with `type_mismatch`, and so is
     a write through a context without `Writes<Position>` in the slot.

   Limit: one gate per position and access kind. Up to four positions, that is at most eight small generic functions,
   which is acceptable; beyond that the gates should be generated, like `tools/vkgen`.
2. *Restricted construction.* Add `pub service ContextGrant { fn authorise() -> bool }`. `Ctx.open` declares
   `needs { ContextGrant }`. Only the scheduler's root (`main`, or the frame loop's root) provides its layer. Probe `p16b`
   shows that a caller without the grant is refused at compile time (`service_wiring`), and that a test with
   `provide { ContextGrant.Allow }` compiles. Residual hole: a function can still declare `needs { ContextGrant }` itself,
   and the compiler accepts it, because authority is declared in signatures. The checker closes that: no system signature
   (any function taking a `Ctx<...>`) may declare `ContextGrant`, and the `kick_context`-style helpers in `contexts.blood`
   stop being `pub`.

**Evidence checked.** `crates/themis/*.blood` and `package.blood`, and `crates/scene/contexts.blood`, `motion.blood`,
`kick.blood`, `fault_inject.blood`; `crates/phoebe/systems.blood` and `world.blood`. Probes `p7`, `p7w`, `p16t`, `p16b`
(Blood 0.0.24, `blood check` and `blood test`). `blood --json map --sig --kind fn crates/scene crates/phoebe crates/themis`
(86 functions; the filter on `Ctx` returns the list above). `blood guide effects` (services, `provide`, `service_wiring`),
`blood guide language` (visibility).

**Not verified.** Two-package visibility: I did not probe a struct literal with `priv` fields from another package (the
guide says it is refused). Writes in the nested form were probed for a positive and an undeclared case only, not for
read-and-write on the same component. Performance of the tuple gates in a release build: not measured (GAP-015 covers
the context cost).

**Risks.** The `needs` grant relies on the checker to forbid self-granting; if the gate check is skipped, the hole is
open. Tuple gates multiply with arity. Moving the store's writes behind gates changes the fault model, which writes
positions directly.

**Follow-up.**
- Themis: tuple declarations and the per-position gates; `ContextGrant` service; make the `contexts.blood` helpers
  private to their package, or route them through the grant. Remove the two-context workaround in `motion.blood`.
- Gate (TASK-021 checker): rule `self-granting` (no system signature declares `ContextGrant`), rule `write-not-owned`
  (writes must be a subset of owns), as in GAP-011.
- M3 store design: move the gates into `gaia.phoebe` (which already depends on `gaia.themis`), make the `World` setters
  package-private through bare `priv fn` helpers (a `priv fn T.f` is file-only, so it cannot be called from another file
  of the package), and move the fault model's writes through those gates or a test-only gate.
- M3 scheduler: build-time check that systems in one phase have disjoint write sets; a test with two overlapping systems.

---

## GAP-011: System manifests are partly checked by hand

**Question.** `observed_writes` is written by hand, reads are not checked, and budgets are not measured. How should
extraction, read checks and budgets work, and what changes in the checker?

**Recommendation.** Make the checker derive the facts it checks from the code: declared reads from the system's signature,
observed writes and reads from the call graph to the gates, the list of systems from signatures, and budgets from
`blood bench` medians. Keep `observed_writes` as a generated, checked-in file diffed against the computed value, in the
way `vkgen --check` works.

**Reasons.**

- The current check is vacuous for writes. `check_writes` compares the hand-written `observed_writes` with `writes`. An
  author who changes both, or omits a write from both, passes. Only the gates themselves show what a system writes.
- The signature is already the authority for reads. `blood --json show gaia.scene.move_entities --sig` returns the
  signature text with the `Ctx<Reads<...>, ...>` types, so a manifest's `reads` can be compared exactly with the types.
- Budgets in the checked-in manifests are far above the measurement. `motion` declares 150 µs and `kick` 50 µs
  (`crates/scene/*.manifest`), 200 µs together. The whole scene frame measures about 5.7 µs median at 4096 entities
  (below), about 35 times less. A budget that loose cannot catch a regression, which is the noise the vision (6.10) warns about.
- Discovery by signature closes a real hole. The gate checks manifests it finds. Nothing requires a manifest for a system
  that has none: `gaia.phoebe.integrate` takes a `World` and writes it, and has no manifest, and the gate does not notice.

**How to extract observed writes.** The write gates are the only write paths (after GAP-007 limit 4 is closed; today
`World.set_position` and `set_velocity` are `pub` and a caller outside the gates exists). Walk the call graph upward from
the write gates with `blood --json show <gate> --callers --kind calls`, and record which systems reach them. Each gate
has a fixed component, so a reached gate names the component. The same walk from the read gates gives observed reads.
Verified: `--callers --kind calls` returns each direct caller with its file and line (for `write_position` and
`set_position`). Not verified: that iterating this walk gives the full transitive set in one pass; `depth` is reported
per caller, and the walk would be done level by level.

**How to check reads.** The signature gives declared reads exactly: `manifest.reads` must equal the set of `Reads<C>` in
the system's context types, and observed reads (from the walk) must be a subset of it. The compiler already rejects an
undeclared read through a context; the walk catches a read that bypasses the gates, which GAP-007 limit 4 forbids.

**Where budgets come from.** From measurement, as 6.10 says. A system gets a `bench_<system>` function in its own package
(`blood bench` requires `mut b: std.perf.Bencher` and no `needs`, so the system's inputs are built inside the bench, as
`crates/core/scene_bench.blood` does). `blood bench --save <tag>` stores the median and p95. `budget_us` is then the
measured p95 times a stated headroom factor, and the manifest records the bench tag. The gate compares a fresh run with
the saved figures and fails on a regression. Blood's `@budget` is a different thing (allocations, steps and copies, per
`blood guide perf`); it stays as a separate check, for example `max_heap_allocs: 0` in the scene frame.

**Checker changes.**
1. `check_writes`: replace the comparison with the generated value; fail when the checked-in `observed_writes` differs
   from the computed one (a `--check` mode, as `vkgen` has).
2. New `read-mismatch`: `reads` must equal the signature's `Reads` set; observed reads must be a subset.
3. New `write-not-owned`: `writes` must be a subset of `owns` (GAP-007 limit 3).
4. New `missing-manifest`: every function whose signature takes a `gaia.themis.Ctx` must have a manifest. Discovery uses
   `blood --json map --sig --kind fn` over `crates/` and `app/`; the filter on `Ctx<` gives the list (verified: it returns
   the scene's systems and the contexts; the filter must exclude the gates and the context helpers).
5. New `budget-regression`: `budget_us` must cite a bench tag; the measured p95 must be within it.
6. Fixtures: add seeded violations for each new rule; the vision's five (undeclared write, budget overrun, nondeterministic
   iteration, and two clean sets) need the determinism check too, which this design does not cover (see follow-up).

**Evidence checked.** `tools/manifest/*.blood` (`check.blood`, `model.blood`, `scan.blood`, `main.blood`);
`docs/engine/SYSTEM-MANIFEST.md`; `crates/scene/*.manifest`; `crates/scene/motion.blood`, `kick.blood`, `contexts.blood`;
`crates/phoebe/systems.blood`. Ran `blood run tools/manifest` (result: 2 files, 0 violations) and `blood test tools/manifest`
(13 passed). `blood --json map --sig`; `blood --json show ... --sig` and `--callers --kind calls` on the gates. Bench figures
below. TASK-021's note "the gate currently has no repository manifests to check" is out of date: the gate reads two.

**Measurements (this container, `blood bench`, -O3, medians).** Scene frame, fixed point (`bench_scene_fixed`): 5,722 ns.
Scene frame, raw `i64` (`bench_scene_raw`): 4,278 ns. These match vision 3.1 within its stated noise. Not measured per
system; the per-system budgets need that.

**Not verified.** Transitive call-graph walks on this project (only depth-1 callers were run). Whether the determinism
class can be checked (for example, no `std.Map` iteration in a `strict` system): not probed. Budget headroom: the factor is
a choice, and the vision does not give one.

**Risks.** A bench that does not reflect a system's real input sizes gives a budget that is not honest. Extraction depends
on the gates; a write that bypasses them is invisible to the walk (hence GAP-007 limit 4 first). A wrong budget is worse
than none if it is loose; the measured-p95 rule is meant to prevent that.

**Follow-up.**
- Per-system bench functions in `crates/scene` (motion, kick) and in `crates/phoebe` (`integrate`, which has no manifest).
- Write the walk as a tool under `tools/manifest` (it runs `blood --json show`), with a `--check` mode for `observed_writes`.
- Add the four rules and fixtures above; update `docs/engine/SYSTEM-MANIFEST.md` (the rules list and the note on
  `observed_writes`), and TASK-021's resolution note.
- Decide the determinism check (vision 6.10's "nondeterministic iteration") as its own gap.

---

## GAP-012: The per-step hash is not an incremental Merkle root

**Question.** `gaia.phoebe`'s `hash_world` hashes the whole world at every step. Vision 6.3 describes an incremental Merkle
root. Should it change, when, and what does it mean for the replay test?

**Recommendation.** Keep the whole-world hash for M2 and the replay test. At M3, design the store so each chunk carries a
cached hash and a dirty flag set by the write gates. At M6, when rollback needs to name the component that diverged,
replace the per-step root with a Merkle root over chunk hashes, and keep the whole-world hash as the reference in tests.
Change only after measuring how many chunks a real step writes.

**Reasons.**

- The cost is real and the whole-world hash is the main cost of a step. Measured at 4,096 entities (this container,
  -O3, medians): `hash_world` about 185 µs; BLAKE3 alone over the 65,552-byte buffer about 154 µs; building the buffer
  about 39 µs. The scene step itself is about 5.7 µs. So hashing is about 32 times the step. Over the 600-frame scene,
  hashing costs about 0.11 s against about 3.4 ms of work.
- An incremental root does not help the M2 scene as written. `motion` writes every entity's position every frame, so
  every chunk is dirty at every step, and the work is the same as the whole-world hash plus the tree. Vision 6.3's success
  test (c), "hashing cost proportional to the dirty chunks", would pass and give no speedup here. Whether it helps
  depends on the write density of the real scene at M6, which has not been measured.
- The replay test compares two runs' traces step by step. It does not pin any hash value (`grep` over the phoebe and scene
  tests finds no constant hash). Changing the hash changes the numbers but not the test's property, so the test survives
  any of the options here.
- The whole-world hash gives only the step. A Merkle root over chunks gives the step and the chunk, and `first_divergence`
  (`crates/phoebe/trace.blood`) then narrows to the component. That is the reason for 6.3, and it matters at M6, not M2.
- Domain separation is missing from the current hash, and a Merkle root needs it. Use a leaf prefix and a node prefix, as
  RFC 6962 and Blood's `pkg/merkle` do (the idea only; see below). Keep concatenation of child hashes, not XOR (6.3).

**Evidence checked.** `crates/phoebe/hash.blood`, `world.blood`, `trace.blood`, `loop.blood`; `crates/scene/replay_tests.blood`
and `crates/phoebe/loop_tests.blood` (no pinned hash); `crates/core/blake3_hash.blood`. Bench in a scratch copy of the
repository (`/tmp/claude-0/s/160481245375/scratchpad/bench`, files `crates/phoebe/hash_bench.blood` and
`hash_parts_bench.blood`, which are probes and are not in the repository). Scene step: `crates/core/scene_bench.blood`,
run in the same scratch copy. Blood's `pkg/merkle` is in the installed skill signature card (`share/skill/pkg.sig`); its
source was not fetched.

**Not verified.** Write density of a real scene (M6). The hash cost on a second machine. Whether a byte-wise buffer build
(the 39 µs) can be halved with slice pushes; `blood guide perf` suggests `push_bytes` over byte-by-byte, and GAP-009 covers
the per-step allocation. These affect the speed, not the choice.

**Risks.** Changing the root at M6 changes every recorded hash; replay tokens written before the change will not verify.
If M3 does not route writes through the gates (GAP-007 limit 4), dirty flags can miss writes and give a false root, which
is worse than a slow one. The whole-world hash must stay as the reference so that a Merkle root can be checked against it
(principle 3, "every optimisation has a reference").

**Follow-up.**
- Now, unrelated to Merkle: reuse the hash buffer (GAP-009) and use slice pushes; keep the replay test as it is.
- M3 store design: chunk size (a named constant; GAP-014 is about content chunking, not this one), a per-chunk cached hash
  and a dirty flag, set only by the gates.
- M6: a Merkle root over chunk hashes with leaf and node domain prefixes; a test that the root changes for a one-bit
  difference and that bisection names the component (vision 6.3 success test b); a test that the whole-world hash and the
  root agree on equality of runs.
- Measure write density on the M2 scene and on the rollback scene before the switch, and record the result in the vision.

---

## GAP-013: Which GPU abstraction does the first render target use?

**Question.** Vision section 10, question 4: does `gaia.prometheus` wrap an existing GPU abstraction, or define its own?

**Recommendation.** Define our own thin layer over the owned Vulkan bindings in `crates/prometheus`, as a Blood `service`
with two layers: a Vulkan layer, and a reference layer that records and checks commands for tests. Do not wrap wgpu, and
do not adopt Blood's `pkg/gpu`.

**Reasons.**

- The contract already decides the API. CONTRACT 2 and 5 and ADR 0004 say Vulkan 1.3 only, through bindings Gaia owns,
  and "no other graphics API is linked". ADR 0010 fixes the loader. A wrapper over another API contradicts these.
- Wrapping wgpu is ruled out by dependency sovereignty. wgpu-native is a third-party library (vision 3.5, CONTRACT 3.2).
  Blood's own `ui` needs `wgpu-native` v29 on Linux (`~/.blood/default/README.md`), so wrapping it brings that library in.
- Blood's `pkg/gpu` is not a backend. It is a pure-Blood contract with an in-memory `Gpu.Sim` layer; "backend drivers
  (Metal, D3D12, Vulkan/wgpu, browser WebGPU) stay outside this package" (its README). Adopting it needs an ADR under
  vision 3.5 and CONTRACT 3.2 (a `pkg/` package), and it would still need a Vulkan backend. Its shader formats include
  WGSL, MSL and DXIL; CONTRACT 7.1 allows only Gaia's own IR compiled to SPIR-V. Its API is WebGPU-shaped (bind groups,
  `write_buffer` alignment), not Vulkan's explicit synchronisation that ADR 0004 asks for.
- A Blood `service` is the seam the vision asks for (3.3, 6.1): `hyperion` declares `needs { Gpu }`, and the Vulkan and
  reference layers both provide it. The reference layer is the second implementation that principle 3 requires, so the
  seam is added when a second implementation exists, as vision 7 says.
- The layer should be small and Vulkan-specific: buffers, images, a render pass with explicit barriers, submit and fence.
  The vision's own risk is "too many abstractions before any game runs"; a general GPU API is not needed for a Linux-only
  target (vision 3.4).

**What to borrow (ideas only).** `pkg/gpu`'s generation-checked resource handles (`ResourceId`, `LeaseTracker`: a stale
handle is refused, and a resource is reclaimed after its fence) fit vision 6.2's stale-handle test. Its encoder, pass,
submit and wait split is a good shape. Both are MIT licensed (`~/.blood/default/LICENSE`, Copyright 2026 Anomaly), so
code could be copied with attribution, but the design should be written to Gaia's needs, not copied.

**Evidence checked.** `docs/adr/0004-vulkan-through-owned-bindings.md`, `0010-runtime-vulkan-loader.md`; CONTRACT sections 2,
3, 5, 7; vision 3.3, 3.4, 3.5, 6.2, 6.13, 7 and section 10 question 4; `crates/prometheus/README.md` and its file list.
Blood: `blood pkg add gpu` in `/tmp/claude-0/s/160481245375/scratchpad/p13` fetched `gpu` 0.1.0 into `blood-src/pkg/gpu`;
read its `package.blood` (`caps: []`), `README.md`, `service.blood` (the `Gpu` service's operations and the note on
external adapters); `blood guide packages` (dependencies and `caps`); `~/.blood/default/share/skill/pkg.sig` (the `gpu.*`
signatures, including `LeaseTracker`, `ResourceId` and `RenderPass`); `~/.blood/default/README.md` (the `ui` Linux requirements).

**Not verified.** Whether `pkg/gpu`'s `Gpu.Sim` layer is fast enough to be a reference executor (not measured). Whether
`pkg/ui`'s Linux path uses `wgpu-native` only, or other native code: read from the README, not from the source. Whether
the Vulkan loader and validation layers run in this container (CONTRACT 5.4 and 5.6; GAP-004 covers the NVIDIA run).

**Risks.** A thin layer can grow into a second engine if it is not bounded by hyperion's needs. Hand-written synchronisation
is the main source of bugs (ADR 0004); the layer must require a barrier comment (CONTRACT 5.5) and be tested on Mesa and
NVIDIA. A later non-Vulkan target would need a new ADR; that is the cost of not wrapping.

**Follow-up.**
- An ADR that records "prometheus defines its own Vulkan-specific layer; no wrapper", superseding nothing, citing 0004 and 0010.
- Define the `Gpu` service in `crates/prometheus` with the smallest operation set hyperion needs (for the M5 milestone).
- The reference layer, for tests, records commands and checks barriers and handle generations.
- Decide whether handle generations follow `pkg/gpu`'s shape or a Gaia design (vision 6.2 success test a).

---

## GAP-016: How does Blood dispatch for the interaction rules?

**Question.** Vision 6.5 selects a rule by the types of two things. Vision section 10, question 7 asks whether Blood has a
dispatch mechanism for this, or whether a generated table is the answer.

**Recommendation.** Use a registered table of plain function values keyed by integer kind ids, filled at the composition root
and checked by a Gaia tool, with a named error (`PairError.NoRule`) for an unregistered pair. Do not use trait-based pair
dispatch, and do not use one closed enum of all shapes.

**Reasons.**

- Blood has no multiple dispatch, and the guide says so: "No `dyn`, associated types or generic trait methods. Use an `enum`,
  `<T: Trait>`, or a `service` with a `layer` per case" (`blood guide traps`). The vision already says this is not confirmed.
- Trait impls for one pair type do not work. I wrote `impl Collide<Sphere> for Sphere` and `impl Collide<Boxy> for Sphere`,
  and both are refused with `overlapping_impl`: the checker keeps one impl per `Self` type, whatever the trait arguments.
  A call, `Collide.collide(a, b)`, is refused with `ambiguous_impl` (probe `p16t`). This matches the limit that Themis's
  header records (GAP-007).
- A closed `enum` of shapes is exhaustive (`blood guide language`: every `match` names every variant), so adding a shape
  from a new module edits the enum. That breaks 6.5's success test (a).
- A table of function values works. `rule_for(a, b) -> Option<fn(Sphere, Sphere) -> bool>` and a `fail PairError.NoRule`
  path compile and pass (probe `p16`). Blood stores plain functions and other closures as `fn(T) -> R` (`blood guide ownership`),
  and those must not capture.
- `@derive` is a fixed set of built-in derives: `Copy`, `Eq`, `Show`, `Ord`, `Hash`, `std.Json`, `std.SoA`, `abi.C`,
  `bind.Pack` and `sql.Row` (`blood guide language`, `perf`, `ffi`). A user-defined generator is not in the guide. So the
  "generated table" is a Gaia build step, like `tools/vkgen`, not a compiler feature. The vision's 3.1 line "compile-time
  code generation: confirmed" should say this.

**Shape of the table.** Each module registers its kinds and its rules at the root. A kind is an integer id, and a rule is a
plain function over one common body type, for example `Body { kind: u64, data: [i64; 4] }`, with each rule decoding its own
kinds from `data`. The decode is unchecked by the compiler; the registration check (below) is what makes it safe. A `Vec`
of rules indexed by `kind_a * KIND_COUNT + kind_b` is the table.

**Where "caught at build time" comes from.** Not the compiler. The generator (a Gaia tool) reads the registrations and
fails when a pair of registered kinds has no rule, or a rule is registered twice. That is the build-time check 6.5 asks for,
and it is a Gaia check, so its tests must cover it.

**Evidence checked.** Vision 3.1, 6.5, 10 question 7; `blood guide language`, `traps` ("Not here yet"), `ownership` (stored
functions), `effects`, `perf`, `ffi` (derive lists); probes `p16` (table: passes) and `p16t` (trait overlap: refused);
`blood --json show` and `blood guide std` for `fn` types.

**Not verified.** The cost of a table dispatch in a hot loop (not measured; a `blood bench` would settle it). Whether
`blood` can express a table with more than one body type without a closed enum (not probed). Whether a user-defined derive
exists in a later Blood release (not checked; the guide lists none).

**Risks.** The `data: [i64; 4]` body loses type safety inside each rule; a wrong decode is silent unless the generator checks
each rule's declared kinds. The table's size is O(kinds squared); 6.5 already names this cost (principle 6 budget).

**Follow-up.**
- Write the registration list and the generator under `tools/` (the generator checks coverage and duplicates).
- Decide the body type (size of `data`, and whether it is Q32.32 per CONTRACT 4.1).
- Tests: adding a shape in a separate module needs no edit to the physics module; an unregistered pair is `PairError.NoRule`;
  the generator fails on a missing pair and on a duplicate.
- Update vision 6.5 ("If Blood gains a dispatch mechanism...") and 3.1 (the derive statement) with the probe results.

---

## Method, limits and what was not done

- Every Blood claim above came from `blood guide <topic>`, `blood --json show` or `map`, `blood check` or `blood test` on a
  probe, or `blood bench` on a scratch copy. No file in the repository was changed except this document.
- The bench figures come from a shared cloud container (vision 3.1: no frequency pinning; compare ratios measured together).
  They are good for a ratio, not for an absolute claim.
- Probes are not in the repository. `/tmp/claude-0/s/160481245375/scratchpad/p7` (tuple reads), `p7w` (tuple writes),
  `p16` (function table), `p16t` (trait overlap), `p16b` (service grant), `bench` (hash and scene timings), `p13` (gpu fetch).
- Not done: no code for any gap; no planning item changed; no ADR written; GAP-015 (context cost in a release build) and
  GAP-009 (hash allocation) are referenced, not researched.
