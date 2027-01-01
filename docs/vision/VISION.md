# Gaia: vision

Status: **Proposed.** This document states where Gaia is meant to go and why. It commits the project to
no API, schedule or module list. Each decision it implies needs its own record in `docs/decisions/` and,
where it changes structure, an ADR in `docs/adr/`.

## 1. Summary

Gaia is meant to be the open, modular, expandable 3D game engine of the future. It is built for Linux, Arch
Linux first; it is written to be lightning fast; it is developed agentic-first, so that AI agents can read,
check and change it safely; and every dependency is part of Gaia itself. Gaia is a 3D game engine written in Blood, the systems language from Anomaly
([github.com/anomalyco/blood](https://github.com/anomalyco/blood)), which describes itself as "a stupidly
fast language for building anything". Gaia is built from small, separately usable modules. Its core bets are:

1. **Declared access, swappable runtime.** Each system declares exactly which components it reads, writes
   and spawns, and receives those rights as a capability context rather than reaching into the world. The
   scheduler, the deterministic replay layer, the rollback layer and the test harness each supply their own
   context implementation. The same system code runs under all four without edits.
2. **Deterministic by construction.** Simulation state is chunked and hashed incrementally, so any two
   runs can be compared, any frame can be replayed, and a divergence can be bisected to the first differing
   component.
3. **Content addressing for assets and products.** Assets, shaders and build products are identified by
   the hash of their inputs. Hot reload becomes a change of hash rather than a mutation.
4. **Neural techniques as optional, falsifiable passes.** Neural radiance caching, neural texture
   compression and Gaussian-splat representations are plugins behind the same interfaces as the
   conventional techniques. Each has a deterministic reference path, so it can be measured against that path
   and turned off.

Several of these ideas are known in research or in other engines. Section 6 says, for each, what exists
already and what Gaia would add. The combination, built on Blood's ownership model, is the part this vision
proposes as new. Section 9 lists the sources.

## 2. Purpose and scope

Gaia exists to let a small team build 3D games and simulations with the rendering and simulation techniques
of the last few years, without paying for monolithic architecture. It should:

- run real-time 3D scenes on desktop GPUs, with a path to consoles and mobile later;
- support both rasterised and experimental neural rendering, chosen per scene or per platform;
- simulate deterministically enough for replay, debugging and rollback networking;
- let any module be replaced, removed or reimplemented without touching the others;
- make a change to a shader, asset or system visible in a running build within a second or two;
- run on Arch Linux as its first platform, with no dependency that Gaia does not own (section 3.5);
- be readable and changeable by an AI agent: every contract is data, every failure is reproducible (section 3.6);
- stay open and expandable: a module can be added, replaced or removed without forking the engine (section 3.3).

It does not aim to be an editor-first product, a general-purpose GUI framework, or a replacement for every
existing engine's ecosystem on day one. Those are non-goals, listed in section 8.

## 3. Premises

### 3.1 The language is Blood, as Anomaly defines it

Gaia is written in Blood from [github.com/anomalyco/blood](https://github.com/anomalyco/blood). TASK-016 checked each
feature this vision relies on against Blood 0.0.24: the repository README (English, and the Chinese README for the
code-generation claim), `blood guide`, and the compiler's own behaviour on probe programs. The status of each is:

- **Compile-time ownership checking, with no garbage collector and no lifetime parameters.** Confirmed. The README says
  so, and `blood guide ownership` says there is "no lifetime syntax" and "no hidden reference counting". A probe showed a
  view that escapes its owner refused at check time. Gaia uses ownership to express phases: a region borrowed for reading
  during a phase cannot be written to during that phase, and the compiler enforces it.
- **Services.** Confirmed. `needs { ... }` and `provide { ... }` are checked at compile time (a probe showed a missing
  `needs` refused with `service_wiring`), and `caps` and `Grant` in `package.blood` bound the host access a package may
  have (`blood guide packages`). This is the mechanism section 6.1 is built on.
- **Refinement types.** Not confirmed. Blood has no refinement types in its type system. The nearest feature is
  `requires` and `ensures` contracts on functions, checked with `requires_violation` and `ensures_violation`. Gaia uses
  contracts for bounds and units, and does not rely on refinement types.
- **Compile-time code generation.** Confirmed for `@derive` only: the built-in derives (`Copy`, `Eq`, `Show`), and the
  package derives the guide shows (`std.Json`, `sql.Row`, `http.Api`). General user code generation is not confirmed. The
  Chinese README's "编译期代码生成" refers to these derives (GAP-028).
- **Incremental checking and testing.** Confirmed. The README says `blood check` reuses earlier results and `blood test`
  skips tests whose results cannot have changed. Test output reports cached results.
- **Native and WebAssembly targets.** Confirmed by the README, and by `blood build --target wasm32-wasip1` in the guide.
- **A package manager and a language server.** Confirmed. `blood pkg` adds, locks and fetches packages, and `blood lsp` is
  the language server. Packages come from Git tags, with no central registry.

Not confirmed: **algebraic effects** and **multiple dispatch**. The guide and README do not describe either, so the vision
does not depend on them.

Two behaviours the design must respect, both from `blood guide traps`:

- **Checked arithmetic traps.** `+`, `-` and `*` trap on overflow (`integer_overflow`), and they do not return a typed
  failure. Gaia's fixed-point code therefore tests for overflow before it operates (ADR 0009), and never relies on a trap.
  `@overflow(wrap)` exists, and Gaia does not use it in simulation.
- **Conversions wrap.** `to_u64()` and similar conversions never trap; a value that does not fit wraps. Gaia limits a
  value before converting it.

The repository states that the language is **pre-alpha** and that breaking changes are expected before 1.0 (README). That
makes the language a dependency with real risk. Gaia must therefore pin a Blood version per release, record each language
feature it uses in a decision, keep a written fallback for any feature that could break, and report gaps upstream rather
than working around them silently. The README also says Blood's cryptography and TLS are early pre-alpha and unaudited
(`std.crypto`, BLAKE3 in `std.hash`, and packages built on them), so Gaia's own hashing and networking must not rely on
them in production until they are audited. Gaia implements its own BLAKE3 (TASK-013).

The earlier claim that the ownership checker has known gaps is not in the repository's README, its docs, or the guide,
so the vision no longer states it. Gaia does not assume the checker is complete. Any unsound case it finds is recorded as a
gap in the planning system.

"Stupidly fast" is the project's own claim. Gaia treats performance as a measured question. The first measurement
is the baseline of TASK-017, taken on one small scene: 4096 entities, each moved one step per frame, in fixed point
(`crates/core/scene.blood`, `scene_bench.blood`).

**Reference machine** (this development container, the only machine available; see the note below):
Intel Xeon @ 2.10 GHz, 4 cores (1 thread per core), 15 GiB RAM, Linux 6.18, Blood 0.0.24 at `-O3`.

**Measured** (`blood bench`, 30 samples, median ns per frame; three runs agreed within about 2%):

| Variant | Median ns/frame | p95 ns/frame |
|---|---|---|
| Blood fixed point (`Fixed`, checked, with `try`/`catch` per entity), before TASK-026 | about 8 600 | not recorded |
| Blood fixed point, after TASK-026 (fast path when the scene is in range) | about 5 600 | not recorded |
| Blood raw `i64` (no checks, the baseline) | about 4 000 | about 4 150 |

The before and after rows were measured in one session, alternating the two versions several times each; the
figures are rounded medians across those runs. The p95 was not recorded for them. Single runs on this container vary by about 30 percent, so compare rows
measured together, not against numbers from another session.

Rival, measured on the same machine (`rustc 1.100.1 -O -C overflow-checks=yes`, 30 batches of 200 frames, with
wider spread than Blood's harness: one run had p95 near 9 000 ns on the raw path):

| Variant | Median ns/frame |
|---|---|
| Rust raw `i64`, overflow-checked | about 4 900 to 5 070 |
| Rust fixed point via `i128`, overflow-checked | about 4 810 to 4 830 |

What the numbers say. Blood's raw path is at least as fast as the Rust rival here. Blood's fixed-point path was about
1.6 times slower than the Rust `i128` version before TASK-026. After TASK-026 the scene checks its range once, when
it is built, and runs the unchecked loop while every value is inside the fast range (ADR 0009 keeps the checks for
any other scene). It is now about 1.2 times the Rust figure, which was measured in an earlier session, so the ratio
is indicative only. The Rust rival is not an identical program: it uses `i128` where Blood uses
`std.u64.mul_wide`, and it counts overflow as a fault without Blood's `try`/`catch` structure. The comparison is a
first measurement, not a verdict. A frame does not allocate: the `@budget(max_heap_allocs: 0)` test passes.

**The machine is not a reference machine in the sense the vision needs.** It is a shared cloud container with no
frequency pinning, so the figures are good for comparing variants on this machine, and not for comparing machines.
Gaia needs a pinned reference machine before any absolute claim is published. Until then, the baseline is the
ratio between variants, and the rule is to re-run the same bench on the same machine before and after each change.

### 3.2 The repository is Blood

The Rust scaffold from the template was removed in [DEC-001](../decisions/DEC-001-replace-rust-with-blood.md),
under [ADR 0001](../adr/0001-replace-rust-with-blood.md). Blood 0.0.24 is pinned in `workspace.blood`. The
habits the Rust rules encoded, such as the 150-line file limit and the single-purpose test, carry over as the
rules in [docs/rules/blood.md](../rules/blood.md).

### 3.3 Modularity is a measurable property

"Highly modular" is a claim the project must be able to fail. This vision treats it as follows:

- each module has a written list of its dependencies, and the list is checked in CI;
- a module can be built and tested without the modules above it in the dependency graph;
- every module that varies in behaviour (renderer, physics, networking, audio) takes that behaviour as an
  argument, not a global, as `docs/rules/principles.md` requires;
- removing an optional module (for example the neural render path) leaves a working engine.

### 3.4 Platform

Linux is the first and, for now, only target. Arch Linux is the reference distribution: rolling releases, current
kernels and current Mesa drivers. Other platforms are added only by a decision that names the cost, since each one
multiplies the surface that must be tested. Blood's own support matrix (Linux x86-64 needs Clang 16 or later and an
Intel Haswell or AMD Zen CPU or newer) sets the lowest CPU Gaia can assume.

### 3.5 Dependency sovereignty

Every dependency is part of Gaia itself. This is a standing policy, not a preference.

- No third-party library is adopted by default. Gaia implements what it needs, in its own packages, under its own tests.
- A package from Blood's `pkg/` directory is a dependency too. Gaia may use one only by an ADR that names why Gaia
  cannot reasonably own the code, and what would replace it.
- The only things outside Gaia are the language and its toolchain, and the system interfaces of the platform:
  the Linux kernel ABI, the Vulkan loader ABI and the Wayland protocols. Gaia reaches those through bindings it owns,
  generated from the public specifications and checked in, so that an upgrade of Blood or of a driver is a reviewed change.
- Bindings are thin. They expose what Gaia uses, and nothing is hidden behind a dependency that Gaia cannot read.
- Each owned package has tests, a budget and a section in its own documentation, so that an agent can inspect it without
  reading the rest of the engine.

The cost is real: Gaia writes more code than a project that adopts libraries, and it must keep that code correct. The
benefit is that the engine's behaviour, its speed and its licence are decided by the project alone, and that a future
change of language or platform touches Gaia's bindings rather than many outside projects.

### 3.6 Agentic-first development

Agents are expected to read, check and change most of Gaia. The design follows from that:

- **Small units.** Files, packages and functions are short and single-purpose, and the rules enforce it (the
  principles and `docs/rules/blood.md`).
- **Contracts as data.** Each package declares its access (`caps`, `needs`), its dependencies and its budget in
  `package.blood`. These are read by the tools, not only by people.
- **Structured output.** Every command the tools run can emit machine-readable output, as Blood's `--json` flag does.
- **Reproducible failures.** A failing simulation produces a replay token that reproduces it exactly, so an agent can
  run the same failure again, and bisect it.
- **Checks before changes.** The gate and the changed-file check tell an agent what it broke, in one run, with file
  and line. No check depends on a human remembering to run it.

### 3.7 Naming: the Titans

Gaia's packages and its features are named for the Titans of Greek mythology, the generation before the Olympians
that ruled the world the Olympians then took over. The names are mnemonic, not decorative: each module's Titan has a
meaning that matches its job, and the mapping is in section 5. A new module takes a Titan whose meaning fits it; a
module that has no fitting Titan is not added until one is found or the naming rule is changed by an ADR.

## 4. Principles

These principles extend the repository's ten principles (`docs/rules/principles.md`). Where the two disagree,
the principles file wins until an ADR changes it.

1. **Access is declared, not assumed.** A system states what it touches. Anything it touches without saying so
   is a defect the compiler or the test harness reports.
2. **Determinism is a property you can test, not a hope.** Every simulation step has a hash. A change that
   breaks replay is a failing test.
3. **Every optimisation has a reference.** A fast path (neural, GPU-driven, cached) is always compared against
   a slow, simple path that defines correct output.
4. **Data first.** Components, chunks and assets are plain data with stable identities. Behaviour is written
   over the data.
5. **Content decides identity.** Two assets with the same inputs are the same asset. A name is a label, not an
   identity.
6. **Every module states its cost.** Each module declares its expected frame-time and memory cost, and the
   scheduler can report when a module goes over it.
7. **Nothing is silently substituted.** When a fallback runs (a neural pass replaced by its reference, a missing
   GPU feature emulated), the frame records it.
8. **Agents are first-class readers.** A change is judged by whether an agent can find, check and explain it from the
   repository alone. Output is structured, and failures are reproducible.
9. **Every dependency is Gaia.** Section 3.5 applies to every package, without exception and without a lasting exemption.
10. **Speed is a budget, measured.** Each module's budget is written down and checked. A claim of speed cites a
    measurement, on the reference machine, against the reference path.

## 5. Architecture sketch

The module map is the direction of dependency, not a final list. Arrows point from a module to what it depends
on. Nothing depends on `platform`, which sits at the edge.

| Module              | Titan, and single purpose                                             | Depends on                    |
|---------------------|-----------------------------------------------------------------------|-------------------------------|
| `gaia.core`         | Gaia (the earth): math, identifiers, content hashes, region allocators | nothing                       |
| `gaia.themis`       | Themis, law: capability contexts, access rights and module manifests  | core                          |
| `gaia.mnemosyne`    | Mnemosyne, memory: generational entity handles, archetype chunks, queries | core, themis              |
| `gaia.cronus`       | Cronus, time: builds the frame graph from declared access; the default context | core, themis, mnemosyne |
| `gaia.phoebe`       | Phoebe, clear sight: fixed-step simulation, incremental Merkle state, replay context | core, themis, mnemosyne |
| `gaia.atlas`        | Atlas, who bears the world: content-addressed store, importers, chunked fragments | core                          |
| `gaia.prometheus`   | Prometheus, fire given to people: the GPU abstraction, resources, command recording, synchronisation | core                          |
| `gaia.hyperion`     | Hyperion, light: rasterisation and mesh-shader passes, the reference path | core, prometheus, themis      |
| `gaia.coeus`        | Coeus, the mind of the sky: optional neural passes, each with a reference | hyperion, prometheus, atlas   |
| `gaia.oceanus`      | Oceanus, the river around the world: Gaussian-splat representation, capture and display | core, prometheus, atlas, hyperion |
| `gaia.ophion`       | Ophion, the primordial serpent of motion: collision and dynamics, with interaction rules selected per type pair | core, mnemosyne, themis |
| `gaia.selene`       | Selene, moonlight: mixing and spatialisation                           | core, themis                  |
| `gaia.tethys`       | Tethys, who joins the sea to the world: rollback and state transfer, built on `gaia.phoebe`'s hashes | core, phoebe       |
| `gaia.metis`        | Metis, counsel and cunning: profiler, replay viewer, divergence finder, asset inspector, the agent interface | everything above, read-only |
| `gaia.theia`        | Theia, sight and shining: windowing, input, file and clock adapters   | core, themis                  |

A game is a composition: it picks contexts and modules, and supplies data. The engine itself contains no game.

## 6. The proposed approaches

Each approach gives the idea, the reason for it, what exists already, what Gaia would add, the risks, and a
test that says whether it worked. The novelty labels reflect the limited search in section 9. They state what
was found, not that nothing similar exists.

### 6.1 Declared-access systems with swappable contexts

**Novelty:** *Recombination.* Bevy already derives each system's access from its parameter types and uses it to parallelise and detect conflicts ([Bevy docs](https://docs.rs/bevy/latest/bevy/prelude/trait.System.html)). The proposed addition is the swappable context: one system body runs unchanged under scheduling, replay, rollback and test. Bevy's conflicts surface as ambiguity warnings, and Gaia must measure that cost too.

**Idea.** A system is an ordinary function. It takes a capability context and declares, in its signature, the
access it needs. The context is the only route to the world. The signature below is illustrative; its final form is decided at M2:

```
system integrate_motion(ctx: Ctx<Read<Velocity>, Write<Position>>, dt: Seconds)
```

Because the context type lists the rights, the compiler can reject a system that reaches for a component it did
not declare: the context simply has no method for it. The engine uses the declarations in four ways:

- The **default context** (`gaia.cronus`) records the declared sets, builds a dependency graph, and runs systems
  with disjoint write sets in parallel. Nothing is parallelised by hand.
- The **replay context** (`gaia.phoebe`) supplies recorded inputs and records a hash after each step.
- The **rollback context** (`gaia.tethys`) runs the same step several times with predicted inputs and keeps the
  branch that matches.
- The **test context** runs a system against a fake world that records each access, so a test asserts on
  behaviour, not on incidental state.

**Why.** The same system code serves four jobs, and each job is a different context. Without this, each job
needs its own version of the code, and the versions drift apart.

**What it costs.** Passing a context adds an argument to every system, and the default context must compile away
in release builds. The ownership checker is not assumed complete (section 3.1), so the context's exclusivity guarantees
must be tested, not assumed.

**Mechanism.** The context is built on Blood's `needs` and `provide` services, which the guide confirms. Algebraic effects are not required. If Blood adds them, the contexts could be expressed as handlers, as a later upgrade.

**Success test.** (a) Reading a component a system did not declare fails to compile. (b) The same system runs under
the replay and default contexts and produces identical hashes. (c) A system's measured cost above its declared
budget is reported by name in the frame report.

### 6.2 Phase freezing with ownership, over generational entity handles

**Novelty:** *Proposed combination.* Generational handles, region-style storage and archetype chunks each exist in
other engines. Using Blood's ownership checker to make a region read-only for the length of a phase, so that parallel
readers need no locks and the rule is enforced by the compiler, is the proposal.

**Idea.** Entities are generational handles (an index plus a generation). A stale handle is detected at use, so it
returns an error rather than another entity's data. This is a library pattern, checked at run time, because the
language's ownership model does not track handle validity. Component storage is split by lifetime, following the
static, dynamic and per-frame split that the Synapse engine uses
([devblog](https://tamaspetii.github.io/devblog/01-welcome-to-synapse-engine)):

- **Static region:** level geometry and definitions, loaded once.
- **Dynamic region:** entities that live across frames.
- **Frame region:** scratch data, freed wholesale at the end of the frame.

During a phase, the frame graph takes a shared borrow of the regions the phase reads. Shared borrows can be held by
many systems at once, and the ownership checker forbids any write while they are held. Parallel reads are therefore
safe by the compiler's rule, not by convention.

**Why.** Game frames spend most of their time in phases that read a lot and write little. The Eurographics 2025
comparison of ECS implementations found the performance trade-offs between designs are still poorly characterised
([paper](https://eprints.staffs.ac.uk/9315/1/cgvc20251224.pdf)), so this design needs measurement, not only argument.

**What it costs.** Regions add a layer users must understand. An entity moving between regions (a dynamic object becoming
static) needs a defined identity rule: the generation survives the move. Shared borrows cannot span a write phase, so the
frame graph must be explicit about phases.

**Success test.** (a) A stale handle returns an error in debug and release. (b) A read-only phase performs no locking on its
read path. (c) A frame region resets in time that does not depend on how many objects it held.

### 6.3 Incremental Merkle state, with generated hashing

**Novelty:** *Engineering, not novelty.* Dirty-path Merkle updates exist in database synchronisation ([pgEdge ACE](https://docs.pgedge.com/ace/design/merkle)), and rollback netcode already hashes state. No paper tying incremental state hashes to a rollback ECS was found. Gaia hashes the concatenation of child hashes, not XOR, because XOR is linear and forgeable. Generating the hashing code from component declarations is the implementation choice.

**Idea.** Component storage is chunked (as in 6.2). Each chunk carries a hash computed from its contents, and the hash of
a world is a Merkle root over its chunks. A chunk's hash is recomputed only when the chunk is written. Code generation
(`@derive`) produces each component's serialisation and hashing from its declaration, so the hashing cannot drift from the
data. Each step then gives:

- a root hash, compared across machines to check that two runs agree;
- a replay log of the inputs that produced each step;
- a bisection tool that, given two diverging runs, finds the first step and then the first component that differs.

**Why.** Desync in networked games is hard to debug because a mismatched hash says only that two machines disagree. A Merkle
structure names the component and the step where it first differed.

**What it costs.** Hashing every chunk every step is too slow, so the write path must mark chunks dirty, and writes go through
the context (6.1), which knows them. Floating-point results must be bit-reproducible across machines, which constrains the math
library and rules out some fast intrinsics. Blood has no refinement types (section 3.1), so fixed-point ranges are stated with `requires` contracts, and the numeric choice is open
(section 10).

**Success test.** (a) Two runs of a scripted scene on two machines produce identical roots for every step. (b) A deliberately
introduced one-bit difference is located to the correct component within one bisection pass. (c) The hashing cost of a step is
proportional to the number of dirty chunks, measured.

### 6.4 Content-addressed assets and products

**Novelty:** *Known technique, applied to the whole asset pipeline.* Content-addressed stores and deterministic asset builds are
used in production. Treating every asset and shader as a pure function of its hashed inputs, with one global cache, is the
proposal. Blood's own incremental builds are a different layer and are not assumed to be content-addressed.

**Idea.** An asset's identity is the hash of its importer version, its source bytes and its import parameters. Outputs are
stored once under their hash. A game's manifest is a list of root hashes. Three consequences follow:

- **Rebuilds are minimal by construction.** A change recomputes exactly the hashes downstream of it.
- **Hot reload is a pointer swap.** A new source produces a new hash, and the running engine swaps the reference at a frame
  boundary. Nothing is mutated in place.
- **Fragments deduplicate.** Large binary assets are split into content-defined chunks. Unity's deterministic Addressables
  builds show the value of reproducible outputs
  ([Unity manual](https://docs.unity3d.com/Manual/build-deterministic-assetbundles-addressables.html)). AWS's write-up on Lore
  shows fragment-level deduplication at scale
  ([AWS Games blog](https://aws.amazon.com/blogs/gametech/how-lore-rethinks-binary-asset-storage-on-aws/)).

**Why.** Game build systems are often stateful and hard to reproduce. A pure model removes the state.

**What it costs.** Small assets gain nothing from chunking, so chunking applies above a threshold. Importers must be versioned,
and changing one changes the hash of everything that uses it, which is correct but can surprise. The chunk size and threshold
are open questions.

**Success test.** (a) Building the same inputs on two machines yields identical root hashes. (b) Editing one texture rebuilds only
its dependents and uploads only the changed chunks. (c) A hot reload takes effect on the next frame with no restart.

### 6.5 Interaction rules selected by type pair

**Novelty:** *Known technique in a new setting, conditional on the language.* Dispatching on the types of two arguments is established
(Julia and CLOS use multiple dispatch). Blood's sources reviewed here do not confirm a multiple-dispatch feature. The approach therefore
uses a mechanism that does not depend on one.

**Idea.** Collision, damage and sound occlusion depend on two kinds of thing at once. A sphere hitting a box behaves differently from a
sphere hitting a sphere. Each interaction is registered against its pair of types, and a table is generated at compile time with
`@derive`-style code generation from those registrations. A module can add a type and its rules without editing the others, and a
pair with no rule is a named error, never a silent default.

If Blood gains a dispatch mechanism, the generated table can be replaced by it without changing the modules that register rules.

**Why.** Interaction matrices grow as the square of the number of types. A generated table keeps each rule next to the types it concerns.

**What it costs.** The number of pairs can grow quickly, so the generated table's size belongs in the module's cost declaration (principle 6).

**Success test.** (a) Adding a new shape in a separate module needs no edit to the physics module. (b) An unregistered pair is a named
error, caught at build time where the types are known.

### 6.6 Neural passes with deterministic references

**Novelty:** *Established research direction.* Neural radiance caches, neural texture compression and neural intersection functions are
active work. The proposal is the engineering rule that governs them: each is a pass with a named reference, a measured budget and a switch.

**Idea.** Three neural techniques are candidates, each behind a `gaia.coeus` interface that the frame graph treats as an ordinary pass:

- **Neural radiance cache.** The Neural Incident Radiance Cache presented with the SIGGRAPH 2025 work on two-level Monte Carlo
  rendering learns incoming light from all directions in real time. The authors report 2 to 25 times less compute than a path-traced
  sample ([project page](https://mishok43.github.io/nirc/)). A mobile GPU cache reports frame rates held on current phones
  ([ACM, 2025](https://dl.acm.org/doi/full/10.1145/3757376.3771399)).
- **Neural texture compression.** Random-access neural compression of material textures
  ([arXiv 2305.17105](https://arxiv.org/pdf/2305.17105)) is the reference point. Its appeal is memory, which suits the store in 6.4.
- **Neural temporal lighting.** Random-access neural compression of temporal lightmaps for dynamic lighting
  ([arXiv 2604.12625](https://arxiv.org/pdf/2604.12625)) is the most recent candidate found.

Every neural pass names the reference it approximates: the conventional rasterised or path-traced result. The frame report records the error
against the reference in debug builds and the time spent in the pass in every build. A neural pass can be disabled per scene, per platform or by
a budget rule, and the frame then runs the reference.

No neural inference library for Blood was identified in the sources. Inference is reached through a native or WebAssembly boundary, and that
boundary is part of this approach's cost.

**Why.** The field moves quickly and its claims are hard to check. A reference path makes each claim testable inside Gaia, and makes a neural pass
removable when it stops paying.

**What it costs.** Neural output is not bit-reproducible across GPUs, which conflicts with 6.3. Neural passes are therefore excluded from the
deterministic simulation path and may change only presentation. This is a hard rule of the vision.

**Training cost.** Neural assets also cost time at build, not only at run time. NVIDIA reports 1 to 15 minutes of training per 4k material set on an RTX 4090 ([NVIDIA](https://research.nvidia.com/labs/rtr/neural_texture_compression/)). The asset manifest records the training cost and the per-frame decode cost beside each other, so that a codec is chosen on both.

**Success test.** (a) Disabling `gaia.coeus` builds and runs the reference path with no other change. (b) Each neural pass reports its error and
cost against its reference. (c) No neural output feeds back into simulation state.

### 6.7 Live splat capture from the engine's own frames

**Novelty:** *Early research, in engines as prototypes.* Gaussian splats are established for captured scenes. Live reconstruction from an engine's
render buffers is the 2026 direction this approach builds on.

**Idea.** A splat representation of a static scene region can serve as a probe for reflections, a cheap background for distant geometry, or a
streamable copy for thin clients. Gaia would build such a representation from its own render buffers, refine it over frames, and treat it as a
`gaia.oceanus` asset under 6.4.

Prototype work already does this. One Unity prototype continuously optimises a Gaussian scene from live render buffers and streams it to thin
clients, with relighting and rigid dynamics ([arXiv 2604.02851](https://arxiv.org/html/2604.02851v1)). SplatBus shares rendered images through GPU
interprocess communication to connect splats to game engines ([arXiv 2601.15431](https://arxiv.org/html/2601.15431)). Surveys note a shortage of
profiling and debugging tools for dynamic splats, which `gaia.metis` could address.

**What it costs.** Dynamic splats are costly to optimise and their quality depends on view coverage. The approach is a candidate for a scene type,
not a replacement for meshes.

**Integration cost.** A secondhand summary of MeshSplatBench reports that fidelity-preserving engine integration can cost 6 to 30 times in speed ([GameDev.net](https://gamedev.net/news/5477/)). The primary paper was not verified, so this is a risk to measure, not a figure to rely on.

**Success test.** (a) A static region captured at runtime renders as a reflection probe within a stated error of a reference reflection. (b) Capture
cost stays inside the module's declared budget.

### 6.8 Capability manifests for modules

**Novelty:** *Known technique, built on 6.1.* Capability-based security and plugin sandboxes are established. Generating a module's load-time check from a
manifest of the capabilities it is granted, with capabilities as move-only values that the ownership checker tracks, is the proposal.

**Idea.** Each module, including game code, ships a manifest listing the capabilities it needs: files, the network, GPU queues, specific components.
The engine grants only those, as values passed in at load. A module cannot name a capability it was not handed, and because capabilities are moved rather
than copied, the ownership checker prevents a module from keeping one after it has passed it on. Hot-reloadable modules (6.4) load under their manifest,
so a reloaded scripting module cannot reach a file it did not declare.

**What it costs.** Manifests must be kept correct. Their enforcement is only as strong as the ownership checker, which has known gaps (section 3.1), so the
sandbox must be tested as part of the gate.

**Success test.** (a) A module that requests an ungranted capability fails at load, with the capability named. (b) A reloaded module keeps its manifest and
its sandbox.

### 6.9 Frame ledger for agents

**Novelty:** *Partly verified as a combination.* Agent-facing introspection and replay exist separately (Argus and VibeGame in the survey below; the Talos and Argus claims rest on a single secondary summary). A typed, hash-chained per-frame record that carries declared access sets and budgets, and that an agent queries rather than parses, was not found in one engine.

**Idea.** Every frame emits a typed, batched, hash-chained record: the systems that ran, their declared access sets, the phase hashes, the input log, and the cost against the declared budget. An agent localises a fault by query ("the first frame where the `Position` hash diverges from the reference run, and the system that wrote it") rather than by running the game.

**Risk.** Ledger volume. Recording every access can become the bottleneck, so the ledger is sampled or batched, and its overhead is a measured budget.

**Success test.** Inject 20 known faults into the M2 scene. An agent with only the ledger and its query tool names the correct system and frame in at least 18 of 20 cases, in at most 5 tool calls each. Ledger overhead stays under 5% of frame time when it is on.

### 6.10 Machine-checkable system contracts

**Novelty:** *Recombination.* Each part exists: declared access drives scheduling in Bevy, and ECS programs whose behaviour is independent of scheduling are formalised in arXiv 2508.15264 ([arXiv](https://arxiv.org/abs/2508.15264)). The proposal is one manifest per system with three parts: its reads and writes, its frame-time budget, and its determinism class.

**Idea.** CI rejects a change that breaks the contract, and agents write against the manifest schema, so violations are caught before review. Budgets are generated from measurement, not hand-written, because hand-written budgets become noise and get disabled.

**Success test.** Ten systems with manifests, and five seeded violations (an undeclared write, a budget overrun, a nondeterministic iteration). CI catches all five and raises no false alarm on the five clean systems.

### 6.11 Reproducibility gate for builds

**Novelty:** *Engineering practice.* Content addressing assumes the hash covers every input. The gate checks that assumption: every build product is built twice in clean sandboxes, and a difference fails the build and names the first differing input in the dependency closure. Unity and Unreal both report cases where cached or cooked output varies between machines ([Unity manual](https://docs.unity3d.com/Manual/build-deterministic-assetbundles-addressables.html), [Unreal forums](https://forums.unrealengine.com/t/non-deterministic-shader-material-texture-cook-for-some-assets-in-packages-built-on-a-virtual-machine/2663203)). The value is the named input, which was not found in those sources.

**Success test.** A hidden input, such as a timestamp, is injected on purpose and the gate names it. A clean build is not flagged. Run in CI, or sampled, because building twice doubles the cost.

### 6.12 Deterministic ordering policy

**Novelty:** *Known practice, written into the vision because §6.3 depends on it.* Hash-table iteration and parallel sort order make output machine-dependent. All engine-internal collections have a defined order, and the reference executor checks it. Fortress Rollback's determinism model requires deterministic iteration and fixed-width serialisation before checksumming ([spec](https://wallstop.github.io/fortress-rollback/specs/determinism-model)).

**Success test.** The M2 scene runs on two machines with different core counts, and the per-step hashes match.

### 6.13 GPU work graphs with a CPU reference

**Novelty:** *Known technique; the reference-oracle pairing is the proposal.* The frame graph is data. A CPU reference executor defines correct output, and a GPU backend runs the same graph with GPU-side scheduling. Work graphs let variable-shape work run without worst-case allocation ([Microsoft](https://devblogs.microsoft.com/directx/d3d12-work-graphs/)), but NVIDIA's deferred-shading case study found that overhead can cancel the gain ([NVIDIA](https://developer.nvidia.com/blog/work-graphs-in-direct3d-12-a-case-study-of-deferred-shading)). The API is D3D12-specific, so Linux support is a separate question that has not been checked.

**Success test.** The same M3 frame graph runs on both backends. The GPU backend must be at least 1.2 times faster on a variable-dispatch scene, and its output must match the reference within a stated tolerance.

### 6.14 Reversible, interval-certified simulation and counterfactual forking

**Novelty:** *Proposed combination.* Full analysis, risks, and success tests are in [REPORT-001-reversible-exact-simulation.md](REPORT-001-reversible-exact-simulation.md).

**Idea.** Building on Gaia's Q32.32 fixed-point math (`gaia.core`), declared-access systems (`gaia.phoebe`), frame ledger (`gaia.ledger`), phase-frozen storage (`gaia.store`), and bounded-reset arenas (`gaia.region`), this proposal adds three capabilities:

- **Fossil-logged reversible simulation:** Reversibility classes in system manifests (`bijective`, `quasi_reversible`, `irreversible`) let frames run backward by inverting Q32.32 updates and popping only the erased bits from a per-frame fossil stream, self-verified against the historical ledger hash.
- **Q32.32 interval-filtered exact geometric predicates:** Two-tier Shewchuk-style collision predicates (fast `std.u64.mul_wide` interval filter escalating to stack-allocated exact fixed-width integer arithmetic only inside the uncertainty band), with zero heap allocations.
- **Counterfactual forking:** Lightweight branch cursors over a phase-frozen base state allow AI agents (`gaia.protocol`) and rollback netcode to test multiple futures without copying the whole world. Prerequisite: store identity on handles (`GAP-031`).

### 6.15 Equality-saturated, proof-carrying shaders and hybrid sparse geometry

**Novelty:** *Recombination and proposed application.* Full analysis, risks, and success tests are in [REPORT-002-eqsat-proof-carrying-shaders.md](REPORT-002-eqsat-proof-carrying-shaders.md).

**Idea.** Because Gaia owns its shader IR to SPIR-V compiler (ADR 0006) and Vulkan bindings (`gaia.prometheus`), it can extend them with:

- **Deterministic e-graph shader optimization:** A bounded equality saturation pass with canonical hash-based tie-breaking inside Gaia's shader IR optimizer to eliminate phase-ordering losses while preserving reproducible BLAKE3 content hashes (6.4).
- **Proof-carrying SPIR-V shaders:** Compact safety certificates (loop trip-count bounds, descriptor/memory bounds, uniform control-flow barriers, instruction budgets) checked by Gaia's own loader before `vkCreateShaderModule`, safely sandboxing mod and agent-authored shaders.
- **Dual-representation sparse voxel and neural irradiance assets:** Explicit neural-free adaptive sparse voxels (SVRaster-style) as the deterministic reference asset paired with optional Neural Irradiance Volumes (NIV) / NeCGS latent accelerations in `.gpak`.
- **CPU-referenced execution graphs:** Modeling GPU-driven work graphs as pure data in `gaia.hyperion`, with a Vulkan 1.3 / CPU dry-run reference path and an optional `VK_AMDX_shader_enqueue` backend (extending 6.13).

### 6.16 Causal-delta multiplayer, reciprocal wave acoustics and self-verifying worlds

**Novelty:** *Proposed architectural synthesis.* Full analysis, risks, and success tests are in [REPORT-003-causal-mesh-wave-acoustics.md](REPORT-003-causal-mesh-wave-acoustics.md).

**Idea.** Extending Gaia's determinism, reference-oracle, and agent-control principles to networking, audio, and gameplay verification:

- **Stratified multiplayer:** Partitioning state via `gaia.themis` manifests into *Island strata* (total-order Q32.32 lockstep + Merkle rollback) and *World strata* (causal δ-CRDT join-semilattices with epoch-compressed causal summaries), connected by typed promotion and demotion events.
- **Reciprocal wave-field acoustics:** Extending 6.6's reference-oracle rule to `gaia.selene`, pairing a deterministic FDTD wave-solver reference with optional Reciprocal Latent Fields (RLF) or Convolutional Neural Operator (CNO) surrogates strictly on the presentation side.
- **Declarative, self-verifying agent worlds:** Adding a compact declarative invariant language and a `check_invariants` command to `gaia.protocol` (`MS-008`) so agents verify spatial, numeric, and causal properties over forked ledger traces without modifying engine source code.

### 6.17 Causal event streams (evolving `Dispatcher` for Gaia)

**Novelty:** *Recombination and proposed unification.* Evaluates the author's Python [Dispatcher](https://github.com/louisgoodnews/Dispatcher) architecture against Gaia. Full analysis, risks, and success tests are in [REPORT-004-causal-event-streams.md](REPORT-004-causal-event-streams.md).

**Idea.** Rather than placing a dynamic, callback-driven pub/sub dispatcher at Gaia's simulation core (which clashes with declared access, phase freezing, zero-allocation loops, and determinism), keep `Dispatcher`'s strongest ideas — immutable events, namespaces, priority order, typed errors, and structured outcome notifications — and transform them into:

- **Phase-delimited, declared-access event streams:** Typed, plain-data buffers in `gaia.region` declared in `gaia.themis` manifests (`reads`/`writes`), with deterministic topological tie-breaking and zero heap allocations.
- **Causal fact stream unified with `gaia.ledger`:** Every emitted event carries a `causal_parent` ID, and the ledger records `DispatcherEventNotification`-style outcomes (errors, counts, non-hashed `cost_ns`), giving agents full causal-lineage queries over `gaia.protocol`.
- **Edge-only dynamic dispatch:** Classic `subscribe`/`dispatch` stays strictly at cold, non-simulation boundaries (`gaia.theia` hotplug, `.gpak` hot-reload, `gaia.protocol` routing).

## 7. Risks

| Risk | Why it matters | Mitigation |
|------|----------------|------------|
| Blood is pre-alpha and its features may change or break | Every approach depends on it | Pin a Blood version per release; record each feature used in a decision; report gaps upstream; keep a fallback for each |
| Ownership checker incomplete | 6.1, 6.2 and 6.8 rely on its guarantees | Test each guarantee with a compile-fail test; record any unsound case as a planning gap |
| "Stupidly fast" is unmeasured | Context passing and generated code must stay cheap | Measure in M1 against a Rust or C baseline on the same scene; publish the numbers |
| Bit-exact determinism across machines is hard | 6.3 and rollback depend on it | Fixed-step, fixed-point or integer math in simulation; floats only in presentation; test on at least two machine types |
| Neural passes are not reproducible | They conflict with determinism | Exclude them from simulation (6.6); measure against the reference |
| Cryptography and TLS are unaudited | Networking depends on them | Do not ship networking that depends on them until audited, or use an audited external implementation through a module boundary |
| Too many abstractions before any game runs | A modular engine can stall on its seams | Milestones start from one playable scene; each seam is added when a second implementation needs it |
| The Rust scaffold and its rules diverge from Blood | Tooling and habits would pull against the vision | Resolved: ADR 0001 replaced the Rust rules, scripts and gate |
| The repository itself was not read | Language details come from the installed toolchain and its guide, not the repository's source | Read the repository, its specification and releases before each upgrade |

## 8. Non-goals

- A graphical editor as the first deliverable. The tools module starts as command-line and inspection tools.
- Support for every platform at once. Desktop GPUs come first.
- Bit-identical neural output. Section 6.6 rules this out.
- A scripting language of Gaia's own. Scripting, where needed, uses Blood and the manifests in 6.8.
- Compatibility with existing engines' asset formats on day one. Import is a later module.

## 9. Research basis

The research was a limited search, run at the time of writing. It was not a systematic literature review. Sources
are grouped by the approach they support.

**The language (3.1).**
- Blood, the language assumed here, by Anomaly: [github.com/anomalyco/blood](https://github.com/anomalyco/blood).
  Blood 0.0.24 was installed from its release and its guide was read with `blood guide` (services, packages,
  testing and style). The repository itself is not attached to this session, so the design relies on the
  installed toolchain and its guide rather than the repository's source.
- Blood's stated gaps and status should be checked against the repository's releases and docs at each upgrade.

**Memory and handles (6.2).**
- Vale's generational references, the source of the handle pattern in the wider literature:
  [vale.dev/blog/generational-references](https://vale.dev/blog/generational-references)
- Vale's regions prototype: [vale.dev/blog/first-regions-prototype](https://vale.dev/blog/first-regions-prototype)

**Algebraic effects (background only, not relied on).**
- Bauer and Pretnar, *Programming with Algebraic Effects and Handlers*: [arXiv 1203.1539](https://arxiv.org/pdf/1203.1539)

**Entity storage and engine architecture (6.2).**
- Synapse Engine, a segmented data-oriented ECS with GPU-driven visibility:
  [devblog](https://tamaspetii.github.io/devblog/01-welcome-to-synapse-engine)
- Eurographics 2025 comparison of ECS implementations:
  [eprints.staffs.ac.uk](https://eprints.staffs.ac.uk/9315/1/cgvc20251224.pdf)
- Arknights: Endfield's customised ECS and render graph, for scale:
  [labs.invenglobal.com](https://labs.invenglobal.com/articles/24006/the-know-how-behind-arknights-endfield-seamlessly-implementing-fields-and-factories-with-unity)

**Determinism and builds (6.3, 6.4).**
- Unity's deterministic Addressables builds:
  [docs.unity3d.com](https://docs.unity3d.com/Manual/build-deterministic-assetbundles-addressables.html)
- AWS Games, on fragment-level binary storage (Lore):
  [aws.amazon.com](https://aws.amazon.com/blogs/gametech/how-lore-rethinks-binary-asset-storage-on-aws/)

**Neural rendering (6.6).**
- Neural Two-Level Monte Carlo Real-Time Rendering (NIRC): [mishok43.github.io/nirc](https://mishok43.github.io/nirc/)
- Random-access neural compression of material textures: [arXiv 2305.17105](https://arxiv.org/pdf/2305.17105)
- Neural dynamic global illumination with random-access temporal lightmaps: [arXiv 2604.12625](https://arxiv.org/pdf/2604.12625)
- Neural radiance cache on mobile GPUs: [dl.acm.org](https://dl.acm.org/doi/full/10.1145/3757376.3771399)

**Gaussian splatting (6.7).**
- Live engine-to-splat streaming prototype: [arXiv 2604.02851](https://arxiv.org/html/2604.02851v1)
- SplatBus, a splat viewer for game engines: [arXiv 2601.15431](https://arxiv.org/html/2601.15431)

**Added after the novelty survey.**
- Bevy system access: [docs.rs/bevy](https://docs.rs/bevy/latest/bevy/prelude/trait.System.html)
- Scheduling-independent ECS programs: [arXiv 2508.15264](https://arxiv.org/abs/2508.15264)
- Dirty-path Merkle updates in database sync: [pgEdge ACE](https://docs.pgedge.com/ace/design/merkle)
- Agent-facing engine interfaces: VibeGame [arXiv 2610.33106](https://arxiv.org/pdf/2610.33106) and Arcane
  [github.com/jsvd/arcane](https://github.com/jsvd/arcane). Argus and Talos are reported only by a secondary summary, and are not verified.
- Agent replay: [arXiv 2607.16200](https://arxiv.org/abs/2607.16200). Its identifier does not match its stated date, and this was not resolved.
- Work graphs: [Microsoft](https://devblogs.microsoft.com/directx/d3d12-work-graphs/), [NVIDIA case study](https://developer.nvidia.com/blog/work-graphs-in-direct3d-12-a-case-study-of-deferred-shading)
- Neural texture training cost: [NVIDIA](https://research.nvidia.com/labs/rtr/neural_texture_compression/)

**Extended vision reports (6.14 to 6.17).**
- [REPORT-001-reversible-exact-simulation.md](REPORT-001-reversible-exact-simulation.md): reversible simulation, Q32.32 interval-filtered exact predicates, and counterfactual forking.
- [REPORT-002-eqsat-proof-carrying-shaders.md](REPORT-002-eqsat-proof-carrying-shaders.md): e-graph equality saturation, proof-carrying SPIR-V shaders, SVRaster/NIV dual assets, and `VK_AMDX_shader_enqueue`.
- [REPORT-003-causal-mesh-wave-acoustics.md](REPORT-003-causal-mesh-wave-acoustics.md): hybrid rollback + δ-CRDT multiplayer, FDTD/RLF/CNO wave acoustics, and declarative invariant verification.
- [REPORT-004-causal-event-streams.md](REPORT-004-causal-event-streams.md): evaluation of [louisgoodnews/Dispatcher](https://github.com/louisgoodnews/Dispatcher), phase-delimited causal event streams unified with `gaia.ledger`, and reactive rules.

**What the search did not settle.** It did not confirm the features of Blood that the vision would most like to use beyond
ownership, refinement types, code generation and incremental builds. It did not find a dedicated study of capability contexts
in game engines, nor a paper tying content hashes to rollback netcode. It did not confirm the SIGGRAPH 2025 program listing for
the neural radiance cache work, which is reported here from the project page. Those gaps are why 6.1, 6.3 and 6.5 are labelled as
proposals or conditional.

## 10. Open questions

1. **Language version.** Which Blood release does M1 pin, and which features in section 3.1 are present in it? Read the
   repository's releases and docs to confirm the summary used here.
2. **Language migration.** Resolved by [ADR 0001](../adr/0001-replace-rust-with-blood.md) and DEC-001: Gaia replaced the
   Rust scaffold, and the Blood rules are in [docs/rules/blood.md](../rules/blood.md).
3. **Numerics.** Fixed-point, integer or soft-float simulation? This decides how hard 6.3 is and which parts of the math library exist.
4. **Graphics API.** Which GPU abstraction is the first target, and does `gaia.prometheus` wrap it or define its own?
5. **Chunking.** The target size and threshold for content-defined chunking in 6.4, to be measured on real assets.
6. **Context cost.** The measured overhead of passing declared-access contexts in Blood, which sets how far 6.1 can go in release builds.
7. **Dispatch.** Does Blood provide a dispatch mechanism suited to 6.5, or is the generated table the long-term answer?
8. **Licence.** The template is dual licensed MIT or Apache-2.0 (`LICENSE-MIT`, `LICENSE-APACHE`). Confirm these still apply, and set the
   copyright holder in `LICENSE-MIT`.
9. **Scope of the first milestone.** Proposed: one scene, one context set, one deterministic replay, one reference render path. Nothing else
   until those are measured.

## 11. Milestones

The milestones are tracked as planning items: MS-001 (M1) to MS-007 (M7), in `docs/planning/milestones/`. The
technical decisions that M1 resolves are recorded in [docs/engine/CONTRACT.md](../engine/CONTRACT.md).

These are stages of proof, not dates. Each ends with a measurement that either supports the vision or changes it.

- **M1, Decide (done).** Pin the Blood version and confirm the features in section 3.1. Resolve open questions 1 to 3. Write the ADRs for the
  language, the rules and the numerics. Measure the baseline speed of Blood on one small scene.
  Outcome: the Blood version is pinned, the section 3.1 features are checked, the open questions are closed (contract section 14),
  and the baseline is measured (TASK-017, with the fixed-point path made faster in TASK-026). ADRs 0005 and 0006 move to M5, and
  ADR 0007 to M4, as planned items (MS-001).
- **M2, Replay.** A scripted scene runs under the default and replay contexts with matching hashes (6.1, 6.3).
- **M3, Store.** The entity store with phase freezing passes the success tests in 6.2.
- **M4, Build.** Content-addressed builds produce identical hashes on two machines, and hot reload works for one asset type (6.4).
- **M5, Render.** The reference rasteriser draws the M2 scene. One neural pass is added behind its reference (6.6).
- **M6, Network.** Rollback over the M2 scene, with desync detection through the Merkle roots (6.3).
- **M7, Explore.** One of 6.5, 6.7 or 6.8 is chosen for a measured prototype, based on M2 to M6.
- **M8, Agent control.** An AI agent can observe, control and check a running scene through a versioned control protocol,
  without direct access to the engine's internals. Its exit criteria are in MS-008; the protocol is not yet specified in section 6.

## 12. What this vision is not

It is not a commitment to every idea in section 6. Several may be rejected once measured, and the vision should then be revised
in the open. Ideas that fail their success test are recorded as such, and the reason is kept.
