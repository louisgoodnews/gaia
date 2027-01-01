# Gaia: vision

Status: **Proposed.** This document states where Gaia is meant to go and why. It commits the project to
no API, schedule or module list. Each decision it implies needs its own record in `docs/decisions/` and,
where it changes structure, an ADR in `docs/adr/`.

## 1. Summary

Gaia is a 3D game engine written in Blood, the systems language from Anomaly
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
- make a change to a shader, asset or system visible in a running build within a second or two.

It does not aim to be an editor-first product, a general-purpose GUI framework, or a replacement for every
existing engine's ecosystem on day one. Those are non-goals, listed in section 8.

## 3. Premises

### 3.1 The language is Blood, as Anomaly defines it

Gaia is written in Blood from [github.com/anomalyco/blood](https://github.com/anomalyco/blood). The features this vision relies on, as confirmed by Blood 0.0.24's own guide (`blood guide`), are:

- **Compile-time ownership checking**, with no garbage collector and no lifetime parameters. Gaia uses
  ownership to express phases: a region borrowed for reading during a phase cannot be written to during that
  phase, and the compiler enforces it.
- **Services.** `needs { ... }` declares the host services a function uses, and `provide { ... }` supplies them
  to a call or a test. This is the mechanism section 6.1 is built on, and `caps` in `package.blood` bounds the
  host access a package may be granted.
- **Refinement types**, which suit units, fixed-point ranges and validated identifiers.
- **Compile-time code generation** (`@derive`, per the repository's Chinese README), which suits generated
  serialisation, hashing and manifests.
- **Incremental checking and testing** (`blood check`, `blood test`), which suits a large modular engine.
- **Native and WebAssembly targets**, and a package manager and language server.

Algebraic effects and multiple dispatch are **not** confirmed by the guide, so the vision does not depend on
them. The guide does not describe content-addressed builds for Blood's own build cache, so Gaia's asset
addressing (6.4) is a layer built on top of Blood, not an assumed feature of it.

The repository states that the language is **pre-alpha**, that breaking changes are expected before 1.0, and
that the ownership checker has known gaps. That makes the language a dependency with real risk. Gaia must
therefore pin a Blood version per release, record each language feature it uses in a decision, keep a written
fallback for any feature that could break, and report gaps upstream rather than working around them silently.
The same source says the cryptography and TLS code is not audited, so Gaia's networking must not rely on it in
production until it is.

"Stupidly fast" is the project's own claim. Gaia treats performance as a measured question and schedules its
first measurement in milestone M0.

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

## 5. Architecture sketch

The module map is the direction of dependency, not a final list. Arrows point from a module to what it depends
on. Nothing depends on `platform`, which sits at the edge.

| Module              | Single purpose                                                        | Depends on                    |
|---------------------|-----------------------------------------------------------------------|-------------------------------|
| `gaia-core`         | Math, identifiers, content hashes, region allocators                  | nothing                       |
| `gaia-access`       | Capability contexts: the access rights a system is given              | core                          |
| `gaia-ecs`          | Generational entity handles, archetype chunks, queries                | core, access                  |
| `gaia-sched`        | Builds the frame graph from declared access; the default context      | core, access, ecs             |
| `gaia-sim`          | Fixed-step simulation, incremental Merkle state, replay context       | core, access, ecs             |
| `gaia-asset`        | Content-addressed store, importers, chunked fragments                 | core                          |
| `gaia-gpu`          | GPU abstraction: resources, command recording, synchronisation        | core                          |
| `gaia-render`       | Rasterisation and mesh-shader passes, the reference path              | core, gpu, access             |
| `gaia-neural`       | Optional neural passes (radiance cache, texture codec), each with a reference | render, gpu, asset    |
| `gaia-splat`        | Gaussian-splat representation, capture and display                    | core, gpu, asset, render      |
| `gaia-physics`      | Collision and dynamics, with interaction rules selected per type pair | core, ecs, access             |
| `gaia-audio`        | Mixing and spatialisation                                             | core, access                  |
| `gaia-net`          | Rollback and state transfer, built on `gaia-sim`'s hashes             | core, sim                     |
| `gaia-manifest`     | Module capability manifests, checked at load                          | core, access                  |
| `gaia-tools`        | Profiler, replay viewer, divergence finder, asset inspector           | everything above, read-only   |
| `gaia-platform`     | Windowing, input, file and clock adapters                             | core, access                  |

A game is a composition: it picks contexts and modules, and supplies data. The engine itself contains no game.

## 6. The proposed approaches

Each approach gives the idea, the reason for it, what exists already, what Gaia would add, the risks, and a
test that says whether it worked. The novelty labels reflect the limited search in section 9. They state what
was found, not that nothing similar exists.

### 6.1 Declared-access systems with swappable contexts

**Novelty:** *Proposed combination.* Capability-passing and declared read/write sets both exist in other
systems, notably in ECS schedulers that derive parallelism from query access. Using a capability context as the
single place where a system's rights are granted, so that replay, rollback and test harnesses are each one more
context implementation, is the proposal.

**Idea.** A system is an ordinary function. It takes a capability context and declares, in its signature, the
access it needs. The context is the only route to the world. The signature below is illustrative; its final form is decided at M1:

```
system integrate_motion(ctx: Ctx<Read<Velocity>, Write<Position>>, dt: Seconds)
```

Because the context type lists the rights, the compiler can reject a system that reaches for a component it did
not declare: the context simply has no method for it. The engine uses the declarations in four ways:

- The **default context** (`gaia-sched`) records the declared sets, builds a dependency graph, and runs systems
  with disjoint write sets in parallel. Nothing is parallelised by hand.
- The **replay context** (`gaia-sim`) supplies recorded inputs and records a hash after each step.
- The **rollback context** (`gaia-net`) runs the same step several times with predicted inputs and keeps the
  branch that matches.
- The **test context** runs a system against a fake world that records each access, so a test asserts on
  behaviour, not on incidental state.

**Why.** The same system code serves four jobs, and each job is a different context. Without this, each job
needs its own version of the code, and the versions drift apart.

**What it costs.** Passing a context adds an argument to every system, and the default context must compile away
in release builds. The ownership checker has known gaps (section 3.1), so the context's exclusivity guarantees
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

**Novelty:** *Known technique, new application to an ECS.* Rollback netcode and state hashing are established in games.
Incremental hashing over archetype chunks, so that the cost of hashing tracks what changed, is the proposal. Generating
the hashing code from component declarations with compile-time code generation is the implementation choice.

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
library and rules out some fast intrinsics. Refinement types can express fixed-point ranges, but the numeric choice is open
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

**Idea.** Three neural techniques are candidates, each behind a `gaia-neural` interface that the frame graph treats as an ordinary pass:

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

**Success test.** (a) Disabling `gaia-neural` builds and runs the reference path with no other change. (b) Each neural pass reports its error and
cost against its reference. (c) No neural output feeds back into simulation state.

### 6.7 Live splat capture from the engine's own frames

**Novelty:** *Early research, in engines as prototypes.* Gaussian splats are established for captured scenes. Live reconstruction from an engine's
render buffers is the 2026 direction this approach builds on.

**Idea.** A splat representation of a static scene region can serve as a probe for reflections, a cheap background for distant geometry, or a
streamable copy for thin clients. Gaia would build such a representation from its own render buffers, refine it over frames, and treat it as a
`gaia-splat` asset under 6.4.

Prototype work already does this. One Unity prototype continuously optimises a Gaussian scene from live render buffers and streams it to thin
clients, with relighting and rigid dynamics ([arXiv 2604.02851](https://arxiv.org/html/2604.02851v1)). SplatBus shares rendered images through GPU
interprocess communication to connect splats to game engines ([arXiv 2601.15431](https://arxiv.org/html/2601.15431)). Surveys note a shortage of
profiling and debugging tools for dynamic splats, which `gaia-tools` could address.

**What it costs.** Dynamic splats are costly to optimise and their quality depends on view coverage. The approach is a candidate for a scene type,
not a replacement for meshes.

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

## 7. Risks

| Risk | Why it matters | Mitigation |
|------|----------------|------------|
| Blood is pre-alpha and its features may change or break | Every approach depends on it | Pin a Blood version per release; record each feature used in a decision; report gaps upstream; keep a fallback for each |
| Ownership checker gaps | 6.1, 6.2 and 6.8 rely on its guarantees | Test each guarantee with a compile-fail test; track the checker's known gaps in a decision |
| "Stupidly fast" is unmeasured | Context passing and generated code must stay cheap | Measure in M0 against a Rust or C baseline on the same scene; publish the numbers |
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

**What the search did not settle.** It did not confirm the features of Blood that the vision would most like to use beyond
ownership, refinement types, code generation and incremental builds. It did not find a dedicated study of capability contexts
in game engines, nor a paper tying content hashes to rollback netcode. It did not confirm the SIGGRAPH 2025 program listing for
the neural radiance cache work, which is reported here from the project page. Those gaps are why 6.1, 6.3 and 6.5 are labelled as
proposals or conditional.

## 10. Open questions

1. **Language version.** Which Blood release does M0 pin, and which features in section 3.1 are present in it? Read the
   repository's releases and docs to confirm the summary used here.
2. **Language migration.** Resolved by [ADR 0001](../adr/0001-replace-rust-with-blood.md) and DEC-001: Gaia replaced the
   Rust scaffold, and the Blood rules are in [docs/rules/blood.md](../rules/blood.md).
3. **Numerics.** Fixed-point, integer or soft-float simulation? This decides how hard 6.3 is and which parts of the math library exist.
4. **Graphics API.** Which GPU abstraction is the first target, and does `gaia-gpu` wrap it or define its own?
5. **Chunking.** The target size and threshold for content-defined chunking in 6.4, to be measured on real assets.
6. **Context cost.** The measured overhead of passing declared-access contexts in Blood, which sets how far 6.1 can go in release builds.
7. **Dispatch.** Does Blood provide a dispatch mechanism suited to 6.5, or is the generated table the long-term answer?
8. **Licence.** The template is dual licensed MIT or Apache-2.0 (`LICENSE-MIT`, `LICENSE-APACHE`). Confirm these still apply, and set the
   copyright holder in `LICENSE-MIT`.
9. **Scope of the first milestone.** Proposed: one scene, one context set, one deterministic replay, one reference render path. Nothing else
   until those are measured.

## 11. Milestones

These are stages of proof, not dates. Each ends with a measurement that either supports the vision or changes it.

- **M0, Decide.** Pin the Blood version and confirm the features in section 3.1. Resolve open questions 1 to 3. Write the ADRs for the
  language, the rules and the numerics. Measure the baseline speed of Blood on one small scene.
- **M1, Replay.** A scripted scene runs under the default and replay contexts with matching hashes (6.1, 6.3).
- **M2, Store.** The entity store with phase freezing passes the success tests in 6.2.
- **M3, Build.** Content-addressed builds produce identical hashes on two machines, and hot reload works for one asset type (6.4).
- **M4, Render.** The reference rasteriser draws the M1 scene. One neural pass is added behind its reference (6.6).
- **M5, Network.** Rollback over the M1 scene, with desync detection through the Merkle roots (6.3).
- **M6, Explore.** One of 6.5, 6.7 or 6.8 is chosen for a measured prototype, based on M1 to M5.

## 12. What this vision is not

It is not a commitment to every idea in section 6. Several may be rejected once measured, and the vision should then be revised
in the open. Ideas that fail their success test are recorded as such, and the reason is kept.
