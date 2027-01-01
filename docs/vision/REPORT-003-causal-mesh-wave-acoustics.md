# Vision Report 003: Causal-Delta Multiplayer, Reciprocal Wave Acoustics & Self-Verifying Agent Worlds

Status: **Proposed research report.** Extends [VISION.md](VISION.md) sections 5, 6.1, 6.6, 6.9, and 6.10, and [MS-008 (M8: Agent control)](../planning/milestones/MS-008-m8-agent-control.md). Commits Gaia to no API or schedule; each proposal needs a measured prototype and ADR before changing [docs/engine/CONTRACT.md](../engine/CONTRACT.md).

## 1. Why this report exists

While Reports 001 and 002 focus on **simulation** and **GPU/rendering**, a futuristic game engine is equally defined by how worlds **scale across players**, **sound physically real**, and **remain safely operable by autonomous AI agents**.

This report proposes three novel architectures built directly on Gaia's existing modules (`gaia.themis`, `gaia.phoebe`, `gaia.tethys`, `gaia.selene`, `gaia.coeus`, `gaia.ledger`, and `gaia.protocol`):

1. **Stratified Multiplayer:** Combining lockstep Q32.32 rollback *islands* with causal $\delta$-CRDT *world strata*.
2. **Reciprocal Wave-Field Acoustics:** FDTD wave-solver reference paired with compact Neural Operator / Reciprocal Latent Field surrogates.
3. **Contract-Verified Agent-Native Worlds:** Extending `MS-008` so AI agents verify gameplay invariants declaratively before committing actions.

## 2. Proposal A: Hybrid Lockstep-Rollback + Causal $\delta$-CRDT World Strata

**Novelty:** *Proposed architectural synthesis.* Rollback netcode (total order, strict lockstep) and $\delta$-CRDTs (strong eventual consistency, causal order) are each well-understood in isolation. Partitioning a single ECS world into **two consistency strata joined by explicit `gaia.themis` boundary contracts** — letting combat stay frame-exact while massive persistent construction/inventory scales peer-to-peer — is the proposed addition.

### The problem

Deterministic rollback (`VISION.md` §6.3, `gaia.tethys`) excels for tight, competitive interactions (fighting, fast physics), because every peer agrees on a total order of inputs. However, it struggles to scale to **large, persistent, player-modified worlds** with thousands of loose props, terrain edits, or cooperative building: a single late packet forces everyone to rewind global state, and every peer must know every input.

Conversely, Conflict-Free Replicated Data Types (CRDTs) allow decentralized, ultra-low-latency peer-to-peer synchronization (as explored in 2025 P2P VR research by Dantas & Baquero), but eventual consistency feels rubbery and unfair for twitch combat or tightly coupled rigid-body collisions.

### The core idea

Classify every component/system in Gaia into one of two **consistency strata** in its `gaia.themis` manifest:

| Stratum | Synchronization model | Good for | Failure / conflict rule |
|---|---|---|---|
| **Island stratum** | Total-order Q32.32 lockstep + Merkle rollback (`gaia.phoebe` + `gaia.tethys`) | Combat, tight rigid-body clusters, projectiles | Divergence bisects via `gaia.ledger` root hash |
| **World stratum** | Causal **$\delta$-CRDT** join-semilattices | Terrain edits, building blocks, loot tables, inventory, social state | Commutative, associative, idempotent merge; never desyncs |

**Crossing the boundary:** When an entity moves from the World stratum into an active Island (e.g., a player picks up or detonates a placed block), a typed **promotion event** snapshots its causal epoch hash and enters the Island deterministically. When the interaction settles, a **demotion delta** commits back to the World stratum.

**Taming metadata overhead:** Recent distributed-systems work notes that classic vector clocks grow linearly with replica count. Gaia addresses this by:
- Transmitting **compact $\delta$-states** (only mutated chunks, keyed by BLAKE3).
- Using **epoch-compressed causal summaries** anchored to periodic ledger checkpoints.
- Storing large static/immutable CRDT history fragments in `.gpak`-compatible content-addressed chunks.

### Fit with Gaia

- Uses `gaia.themis` manifests (already enforced by CI) to statically forbid an Island system from reading an unpromoted World-stratum CRDT directly.
- Keeps `gaia.phoebe`'s fixed-point determinism intact for every competitive mechanic.
- Aligns with Gaia's dependency sovereignty policy (`ADR 0002`): simple join-semilattices and delta framing are small enough to own in `gaia.tethys` with property-based fuzz tests.

### Success test

- Build a test harness with 4 simulated peers (with 80–150 ms jitter and 5% packet loss) running a scene with 1 active combat island (16 entities) and 1 000 shared World-stratum props.
- **Pass criteria:** (a) All 4 peers converge to byte-identical World-stratum hashes after partition heal. (b) Island-stratum combat rolls back cleanly without touching or re-syncing the 1 000 props. (c) Metadata overhead per delta packet remains bounded as peer count scales from 2 to 16.

## 3. Proposal B: Reciprocal Wave-Field Acoustics with Neural Operator Surrogates

**Novelty:** *Established 2024–2026 research direction applied under Gaia's reference-oracle contract.* Extends `VISION.md` §6.6 (neural passes with deterministic references) from graphics (`gaia.hyperion` / `gaia.coeus`) to audio (`gaia.selene`).

### The problem

Most game audio engines still rely on geometric ray-tracing or hand-authored reverb zones. Those approaches miss critical low-frequency **wave phenomena** — diffraction around corners, standing-wave room modes, smooth occlusion through doorways, and interference — that make virtual spaces feel physically believable.

Solving the full 3D acoustic wave equation (FDTD or FEM) in real time is computationally prohibitive due to strict Courant–Friedrichs–Lewy (CFL) time-step limits.

### The core idea

Adopt the exact same dual-path architecture Gaia uses for neural rendering:

1. **Reference path (`gaia.selene` + offline baker):** A deterministic FDTD wave solver (extending recent 2D/3D FDTD game-engine workflows) computes ground-truth pressure fields and impulse responses (IRs) for static level geometry.
2. **Accelerated runtime path (`gaia.coeus` audio plugin):** Either:
   - **Reciprocal Latent Fields (RLF, 2026):** Volumetric grids of compact trainable latent embeddings backed by Riemannian metric learning that compress massive precomputed IR sets by orders of magnitude while preserving perceptual wave accuracy.
   - **Convolutional Neural Operator (CNO) surrogate:** Trained to predict time-varying acoustic wave propagation with moving sources/doors — bypassing CFL time-stepping and achieving >100× speedups over classic FDTD grids in published benchmarks.
3. **Hard determinism boundary:** Just like visual neural passes (`VISION.md` §6.6), wave surrogates run strictly on the **presentation side**. They read the simulation's frozen geometry/sound-event state and **never** feed back into simulation hashes (e.g., AI hearing uses a separate deterministic Q32.32 visibility/attenuation query).

### Fit with Gaia

- Content-addressed `.gpak` storage (`ADR 0007`) stores both the reference FDTD bake parameters and the compressed RLF/CNO weights keyed by geometry hash.
- Removing `gaia.coeus` leaves a working, deterministic geometric + baked-IR audio path in `gaia.selene`.
- Per-frame budget reporting tracks audio convolution and inference cost alongside rendering passes.

### Success test

- Bake one multi-room scene with an occluding doorway and a moving sound source.
- **Pass criteria:** (a) Runtime surrogate matches the FDTD reference diffraction attenuation curve within a stated dB error tolerance across 20 test listener positions. (b) Memory footprint of the compressed field is at least 10× smaller than raw uncompressed impulse responses. (c) Disabling `gaia.coeus` produces no simulation hash change.

## 4. Proposal C: Declarative, Self-Verifying Agent-Native Worlds

**Novelty:** *Recombination.* Builds on Declarative ECS (DECS) semantics, scheduling-independent ECS theory (arXiv 2508.15264), and Gaia's active `MS-008` (`gaia.protocol`).

### The problem

Today's `gaia.protocol` (`EPIC-022`, `EPIC-023`) lets an agent read `banner`, `list_systems`, `step`, and `read_frames`. While useful for replay and fault localization, a futuristic agentic engine needs agents to answer **semantic gameplay questions** safely: *"Can an entity ever leave the arena bounds?"*, *"Does adding a new interaction rule violate conservation of energy or frame budget?"*, *"Did this patch break the win condition?"*

### The core idea

Introduce a small **declarative invariant language** (data, not arbitrary code) stored alongside system manifests:

- **Spatial & numeric invariants:** e.g., `pos.x in [-MAX, MAX]`, `energy_total <= initial_energy + eps` (expressed over Q32.32 values).
- **Access & phase invariants:** enforced statically by `gaia.themis` and `tools/manifest`.
- **Causal & replay invariants:** e.g., *"swapping two independent input events within the same frame yields the same digest."*

Expose these invariants as a first-class **`check_invariants`** command in `gaia.protocol`, paired with the counterfactual forking primitive from Report 001. An AI agent (or human designer) can:
1. Fork the live scene,
2. Inject adversarial inputs or mutated parameters,
3. Check invariants over the resulting `gaia.ledger` trace, and
4. Receive a **minimal reproducible replay token + failing system digest** whenever an invariant breaks — without ever modifying engine source code.

### Fit with Gaia

- Naturally extends `EPIC-024` (rights model), `EPIC-025` (CLI parity), and `EPIC-026` (scripted fault diagnosis) in `MS-008`.
- Turns QA, fuzzing, and gameplay balance verification into first-class, machine-readable engine operations.

### Success test

- Define 5 semantic invariants over `gaia.scene` and seed 5 subtle gameplay violations (e.g., slow energy leak, boundary escape after 300 frames, order-dependent input bug).
- **Pass criteria:** (a) A scripted agent using only `gaia.protocol` detects all 5 violations and emits minimal replay tokens reproducing each. (b) Clean runs pass all 5 invariants with zero false alarms. (c) Invariant checking overhead stays under 5% of frame time when enabled.

## 5. Cross-report synthesis: how the three reports fit together

| Core pillar | Report | Primary Gaia crates | Key payoff |
|---|---|---|---|
| Simulation & physics | [REPORT-001](REPORT-001-reversible-exact-simulation.md) | `gaia.core`, `gaia.phoebe`, `gaia.ophion`, `gaia.store`, `gaia.region` | Zero-snapshot rollback, exact collisions, cheap agent forks |
| Shaders & geometry | [REPORT-002](REPORT-002-eqsat-proof-carrying-shaders.md) | `gaia.prometheus`, `gaia.hyperion`, `gaia.coeus`, `.gpak` | Deterministic optimal SPIR-V, sandboxed UGC/agent shaders, hybrid sparse geometry |
| Networking, audio & agents | REPORT-003 (this file) | `gaia.tethys`, `gaia.selene`, `gaia.themis`, `gaia.protocol`, `gaia.ledger` | Scalable P2P + lockstep worlds, wave acoustics, self-verifying gameplay |

## 6. Research basis

- CRDT-based state synchronization in P2P VR (Dantas & Baquero, 2025) and $\delta$-CRDT metadata/vector-clock scaling: [arXiv](https://arxiv.org).
- Acoustic wave modeling using 2D FDTD for dynamic sound rendering in game engines (arXiv:2507.09376): [arXiv](https://arxiv.org/abs/2507.09376).
- Reciprocal Latent Fields for precomputed sound propagation (arXiv:2606.01851): [arXiv](https://arxiv.org/abs/2606.01851).
- GPU-accelerated interactive auralization of reverberant spaces (arXiv:2509.04390): [arXiv](https://arxiv.org/abs/2509.04390).
- Neural Operators (CNO/FNO) for fast acoustic wave simulation: [Stanford](https://www.stanford.edu).
- Declarative Entity-Component-Systems (DECS) with small-step operational semantics: [SBC OpenLib](https://sol.sbc.org.br).
- Scheduling-independent ECS programs (already cited in `VISION.md`): [arXiv:2508.15264](https://arxiv.org/abs/2508.15264).
