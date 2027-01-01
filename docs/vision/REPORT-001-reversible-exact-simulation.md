# Vision Report 001: Reversible & Interval-Certified Simulation

Status: **Proposed research report.** Extends [VISION.md](VISION.md) sections 6.1, 6.2, 6.3, and 6.12. Commits Gaia to no API, ADR, or milestone; each proposal needs a measured prototype and an ADR before entering [docs/engine/CONTRACT.md](../engine/CONTRACT.md).

## 1. Why this report exists

Gaia already has the hardest prerequisites for next-generation simulation in place:

- **Q32.32 integer fixed-point simulation** in `gaia.core` (`fixed.blood`, ADR 0009), avoiding floating-point drift and `libm`.
- **Swappable capability contexts and declared access** in `gaia.themis` and `gaia.phoebe`.
- **Per-frame state hashes and per-system digests** in `gaia.ledger`.
- **Stale-safe generational handles, phase freezing, and bounded-reset frame regions** in `gaia.store` and `gaia.region`.
- **A versioned agent control protocol** in `gaia.protocol` (`MS-008`).

Most game engines bolt determinism, rollback, collision robustness, and agent sandboxing onto a mutable floating-point core. Because Gaia does *not* carry that legacy, it can target three capabilities that are rarely combined in a single real-time engine:

1. **Delta-reversible simulation** (running frames *backward* using erased-bit logs instead of world snapshots).
2. **Interval-filtered exact geometric predicates** over Q32.32 fixed-point coordinates (zero tunneling and zero sign-flip artifacts on the collision manifold).
3. **Zero-copy counterfactual forking** so AI agents and rollback netcode can explore multiple futures from any ledger frame.

## 2. Proposal A: Fossil-Logged Reversible Simulation (Zero-Snapshot Rollback)

**Novelty:** *Proposed combination.* Reverse computation is studied in discrete-event simulation and theoretical reversible computing, while modern physics engines increasingly adopt *incremental delta snapshots*. Combining **declared-access Blood systems**, **integer-only Q32.32 arithmetic**, and **minimal erased-bit "fossil logs"** to step a game world backward without snapshotting changed components is the proposed addition.

### The problem with snapshots

Traditional rollback netcode (GGPO-style) and time-travel debuggers snapshot the simulation state every tick. Even with incremental dirty-chunk snapshots, memory bandwidth and cache pollution grow with the number of *active* entities, because every moving object writes new position and velocity bytes every frame.

### The core idea

In Q32.32 integer arithmetic, many simulation updates are **nearly bijective**:

- `pos += vel` is *strictly* reversible (`pos -= vel`) as long as overflow is checked (which ADR 0009 already does).
- Symplectic Euler or leapfrog integration with constant integer gravity is invertible up to the bits dropped by right-shift scaling (`mul_wide >> 32`).
- State mutations that genuinely erase information — clamping, damping, entity despawn, discrete collision impulse overwrite, or branch selection — emit a compact, typed **fossil record** into the frame region (`gaia.region`): just the discarded low bits or the overwritten pre-value.

Each `gaia.phoebe` system manifest (`docs/engine/SYSTEM-MANIFEST.md`) could declare a fourth field alongside reads, writes, and budget: a **reversibility class**:

| Class | Meaning | Reverse strategy |
|---|---|---|
| `bijective` | Exact integer inverse exists | Run generated inverse step; 0 fossil bytes |
| `quasi_reversible` | Mostly invertible; drops low bits or clamps | Run inverse step + pop erased bits from fossil stream |
| `irreversible` | Arbitrary overwrite / structural spawn-despawn | Record delta before-image for touched handles only |

### Fit with Gaia

- `gaia.core`'s checked Q32.32 operations (`fixed.blood`) already know when overflow or rounding occurs; returning the truncated low 32 bits of a `mul_wide` product is nearly free.
- `gaia.region` provides bounded, O(1)-reset ring storage for per-frame fossil streams.
- `gaia.ledger` already records per-system digests, so every reverse step can **verify its own inversion** by checking that the restored frame's Merkle root matches the historical ledger hash.

### Risks and trade-offs

- **Constraint solvers.** Iterative contact solvers (sequential impulses) converge via order-dependent loops and are generally `irreversible`, requiring delta records for contact warm-start caches.
- **CPU vs. memory.** Running an inverse step trades ALU cycles for memory bandwidth. On small worlds snapshots win; on large active worlds with simple dynamics, fossil logs win.

### Success test

- Extend the M2 scene (`gaia.scene`) with 4 096 moving bodies and run 600 frames forward, then 600 frames *backward* using only the inverse step and fossil stream.
- **Pass criteria:** (a) Frame 0's restored state hash matches the original Frame 0 hash bit-for-bit. (b) Peak per-frame fossil log size is at least 3× smaller than a full dirty-state snapshot of the active entities. (c) Unverified inverse mismatch immediately names the offending system via `gaia.ledger`.

## 3. Proposal B: Q32.32 Interval-Filtered Exact Geometric Predicates

**Novelty:** *Known technique (Shewchuk's adaptive predicates + dynamic interval filters), repurposed for fixed-point game physics.* Widely used in computational geometry and CAD, rarely integrated natively into real-time game collision engines.

### The problem

In standard floating-point physics engines, orientation (`orient3d`), plane-side, and in-sphere tests suffer catastrophic rounding flips when geometry is nearly coplanar or nearly collinear. The result is invisible cracks, ghost collisions, stacking jitter, and tunneling — bugs that are even worse when cross-CPU floating-point behavior differs.

### The core idea

Structure every narrow-phase geometric predicate in Gaia's physics module (`gaia.ophion`) as a **two-tier filter**:

1. **Fast tier (Q32.32 wide integer / interval check):** Compute the determinant sign using `std.u64.mul_wide` with a precomputed conservative error bound (mirroring how `crates/core/scene.blood` checks its fast-path range once after TASK-026). For the vast majority of pairs, the sign is certified without branching.
2. **Exact tier (stack-allocated limb expansion):** Only when the determinant lies inside the uncertainty band (near-coplanar / near-degenerate), escalate to a small exact integer expansion (e.g., 128-bit or 256-bit fixed-width signed integer arithmetic) — **never** allocating on the heap, preserving Gaia's `@budget(max_heap_allocs: 0)` simulation invariant.

Because all inputs are already Q32.32 integers, exactness is **finite and statically bounded** — unlike IEEE-754 adaptive expansions, an input coordinate range directly fixes the maximum bit width needed for an exact determinant!

### Fit with Gaia

- Honors `docs/engine/CONTRACT.md` §4 (no floats in simulation, `std.u64.mul_wide` products, zero `libm`).
- Eliminates nondeterministic contact-manifold flips across machines without expensive tolerance hacks.
- Fits naturally inside `gaia.ophion` (collision and dynamics) as pure functions over plain data structs.

### Risks and trade-offs

- Higher worst-case latency when thousands of objects sit simultaneously coplanar on a flat floor (e.g., stacked crates). Must be mitigated with static bounding-width analysis and benchmarked against the uncertified fast path.
- Requires careful overflow proofs for 3×3 and 4×4 determinants whose intermediate bit widths can reach 192–256 bits.

### Success test

- Construct a pathological stress suite of 1 000 near-coplanar, grazing-angle tetrahedron and triangle-ray queries where naive Q32.32 truncation flips the sign.
- **Pass criteria:** (a) 0 sign errors against a Python arbitrary-precision oracle. (b) Fewer than 1% of random broad-phase-surviving pairs escalate to the exact tier. (c) Zero heap allocations across the entire stress suite.

## 4. Proposal C: Counterfactual Forking for Agents and Rollback

**Novelty:** *Recombination.* Builds directly on `gaia.store` (phase freezing), `gaia.phoebe` (deterministic loop), and `gaia.protocol` (`MS-008`).

### The core idea

In an agentic-first engine, AI agents should not have to mutate the live scene (or copy the entire world) to test a hypothesis like *"if I change `kick`'s force or revert input at frame 42, does the divergence disappear?"*

With phase-frozen shared regions and Proposal A's delta/fossil log:

- A `fork` command over `gaia.protocol` captures a lightweight **branch cursor** (frame index + fossil cursor + input override slice) referencing the **frozen, read-only base state**.
- The branch executes purely into a scratch overlay backed by a `gaia.region` arena.
- The agent reads the forked frame digests, compares them against the main `gaia.ledger`, and drops the branch in O(1) time when the region resets.

### Fit with Gaia

- Unifies **rollback prediction** (`gaia.tethys`), **time-travel debugging** (`gaia.metis`), and **agent hypothesis testing** (`gaia.protocol`) under one primitive.
- Enforces safety via Blood's ownership model: the frozen base region cannot be mutated while any counterfactual fork borrows it.

### Risks and trade-offs

- Requires store identity tags on handles so a handle minted inside a fork cannot be dereferenced against the base store (directly related to open gap `GAP-031`, handles carrying no store identity).

### Success test

- Over `gaia.protocol`, fork the M2 scene at frame 50 into 8 concurrent counterfactual branches with distinct input overrides, step each 30 frames, inspect their digests, and discard all 8.
- **Pass criteria:** (a) The live session's frame hash at frame 50 and beyond is completely unchanged. (b) Peak memory scales with *divergent* writes across the 8 branches, not 8× full world size. (c) Using a forked entity handle against the base store returns a typed error.

## 5. Recommended next steps (if pursued)

1. Close `GAP-031` (store identity on handles) as a prerequisite for safe counterfactual forking.
2. Prototype a 2-tier Q32.32 `orient2d` / `orient3d` predicate in `gaia.core` or a new `gaia.ophion` crate and benchmark escalation rates.
3. Add a `reversibility` experiment on `gaia.scene` measuring fossil-log bytes vs. dirty-state snapshots before proposing any manifest schema change.

## 6. Research basis

- Incremental rollback and input-driven deterministic physics engines (e.g., Box2D deterministic rollback discussions, custom delta-snapshot physics architectures): [box2d.org](https://box2d.org), [Ruoyu Sun on deterministic lockstep/floating-point drift](https://ruoyusun.com).
- Reverse computation and reversible simulation fundamentals: [Georgia Tech reversible simulation research](https://www.cc.gatech.edu), [CWI reversible computing notes](https://www.cwi.nl).
- Proof-oriented, allocation-free, fork/rewind game kernels: formal deterministic kernel patterns enabling MCTS/search via replay and fork.
- Exact geometric predicates and dynamic interval-arithmetic floating-point filters: Jonathan Shewchuk's adaptive precision predicates, [Stanford computational geometry notes](https://graphics.stanford.edu), and [HAL interval filter papers](https://hal.science).
- Differentiable physics contact discontinuity challenges (background context for why exact contact signs matter before gradient-based optimization): [Nimble Physics (RSS)](https://www.roboticsproceedings.org).
