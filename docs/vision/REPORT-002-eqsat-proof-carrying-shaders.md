# Vision Report 002: Equality-Saturated, Proof-Carrying Shaders & Hybrid Sparse Geometry

Status: **Proposed research report.** Extends [VISION.md](VISION.md) sections 6.4, 6.6, 6.7, and 6.13, and builds on [ADR 0006](../adr/0006-gaia-shader-ir-to-spirv.md) and [ADR 0010](../adr/0010-runtime-vulkan-loader.md). Commits Gaia to no API or schedule; each idea requires a prototype and ADR before altering [docs/engine/CONTRACT.md](../engine/CONTRACT.md).

## 1. Why this report exists

Gaia already chose to **own its entire shader compiler** (Gaia shader IR → direct SPIR-V, no GLSL/HLSL/WGSL, no Slang) and **own its Vulkan bindings** (`gaia.prometheus` + `tools/vkgen`). Most engines cannot radically reinvent shader compilation or GPU safety because they treat GLSL/HLSL/DXC/Slang as opaque black boxes.

Owning the IR end-to-end opens four genuinely novel, futuristic capabilities:

1. **Deterministic e-graph equality saturation** directly inside Gaia's shader IR optimizer.
2. **Proof-carrying SPIR-V shaders** whose termination, bounds, and barrier safety are verified by Gaia before dispatch.
3. **Hybrid neural-free sparse voxel rasterization + Neural Irradiance Volumes** packaged as dual-representation `.gpak` assets.
4. **CPU-referenced Vulkan execution graphs** bridging `VK_AMDX_shader_enqueue` with deterministic replay oracles.

## 2. Proposal A: Deterministic E-Graph Superoptimization in Gaia's Shader IR

**Novelty:** *Recombination of cutting-edge compiler research (2025–2026) with content-addressed game assets.* MLIR's native `eqsat` dialect and tensor kernel superoptimizers (e.g., EquiForge 2026) exist in compiler research; embedding a **compact, deterministic, content-addressable e-graph optimizer** inside a game engine's own shader IR pipeline is the proposed addition.

### The problem

Traditional shader compilers apply rewrite passes sequentially (algebraic simplification → constant folding → FMA fusion → dead-code elimination). Because pass ordering destroys opportunities discovered later (the *phase-ordering problem*), two mathematically identical material graphs can compile to wildly different SPIR-V instruction counts and register pressures depending on how a human or AI agent wrote the expression.

### The core idea

Run a **bounded, deterministic equality saturation pass** on pure arithmetic and matrix sub-graphs of Gaia's shader IR *before* lowering to SPIR-V:

- Nodes in the e-graph represent IR operations; **e-classes** group provably equivalent expressions.
- Rewrite rules (associativity, distributivity, reciprocal/sqrt folding, FMA pairing, dot-product factoring) saturate non-destructively up to a fixed node/iteration budget.
- A **cost model** calibrated to the target GPU feature profile (ALU vs. register pressure vs. SFU ops) extracts the lowest-cost equivalent expression.
- **Deterministic tie-breaking** (total ordering by canonical node hash, matching `VISION.md` §6.12) ensures identical IR always produces byte-identical SPIR-V across machines — preserving Gaia's content-addressed build cache (`VISION.md` §6.4).

### Why this matters for Gaia's agentic workflow

AI agents generating or modifying shaders do not have to hand-tune low-level FMA/vector intrinsics. They write clean, readable shader IR; the e-graph finds the optimal equivalent form, and the extraction report can be emitted as JSON so agents inspect *which rewrite won* and its estimated cost.

### Risks and trade-offs

- **Exponential blowup.** Unbounded e-graphs explode in memory. Mitigation: apply saturation per basic block / pure expression DAG (not whole-program CFGs initially), enforce a strict hard node cap, and adopt **guided equality saturation** heuristics (or compact sub-graph pruning as in recent 2025–2026 work).
- **Floating-point reassociation.** Rewriting FP expressions can change shading precision slightly. Rules must be tagged as *exact* vs. *fast-math-permissible* and governed by the shader's manifest contract.

### Success test

- Implement a small rewrite rule set (30 rules covering PBR vector/dot/FMA math) on Gaia's upcoming shader IR (`TASK-010`).
- **Pass criteria:** (a) Two semantically equivalent material shaders written in different styles lower to **byte-identical** SPIR-V. (b) On a benchmark suite of 20 PBR kernels, register pressure or instruction count drops by ≥ 10% compared to a sequential pass pipeline. (c) Two builds on separate runs produce identical BLAKE3 hashes for every emitted shader.

## 3. Proposal B: Proof-Carrying Shaders & Bounded GPU Contracts

**Novelty:** *Proposed application of Proof-Carrying Code (PCC) to Vulkan/SPIR-V game shaders.* While `spirv-val` checks syntax and structural legality, it does not guarantee bounded execution time, freedom from GPU hangs, or sandbox compliance for untrusted mods, user-generated content (UGC), or AI-authored shaders.

### The problem

Game engines increasingly ingest shaders from third-party creators, marketplace mods, or autonomous AI agents. A single infinite loop or out-of-bounds descriptor access can trigger a GPU device-lost timeout (TDR) and crash the entire session — or worse, exploit driver compiler bugs.

### The core idea

Extend Gaia's capability/manifest philosophy (`gaia.themis`, `VISION.md` §6.8 & §6.10) to the GPU boundary. Every shader package emitted by Gaia's compiler ships with a **compact safety certificate** alongside its SPIR-V words:

1. **Guaranteed termination:** Every loop carries a statically checked trip-count bound (or decreasing variant) verified by a tiny, auditable linear-time checker before `vkCreateShaderModule`.
2. **Bounded memory & descriptors:** Every buffer/image index is proven within declared binding bounds (or guarded by checked bounds-insertion emitted by the compiler).
3. **Barrier & subgroup discipline:** Every workgroup barrier is proven to execute in uniform control flow (matching Vulkan's strict requirements and avoiding driver-specific hangs).
4. **Budgeted instruction/register envelope:** The certificate records max dynamic instructions per invocation, allowing the scheduler to reject shaders that exceed a scene's frame budget *at load time*.

Because **checking** a certificate is far simpler and faster than **generating** one, Gaia's runtime loader in `gaia.prometheus` stays tiny, deterministic, and completely free of heavy external verification dependencies (honoring ADR 0002, dependency sovereignty).

### Fit with Gaia

- Directly extends the trust model of `gaia.themis` from CPU systems to GPU pipelines.
- Prevents an AI agent iterating over `gaia.protocol` from crashing the GPU with malformed or runaway shaders.
- Keeps Khronos's `spirv-val` strictly as a CI oracle (`docs/engine/CONTRACT.md` §7.3), while Gaia's own checker enforces *stronger* safety invariants.

### Success test

- Seed 15 unsafe shaders (infinite loop, non-uniform barrier, out-of-bounds buffer store, undeclared descriptor access, excessive instruction budget) plus 15 clean PBR/compute shaders.
- **Pass criteria:** (a) Gaia's certificate checker rejects all 15 unsafe shaders at load time with a structured error naming the violated clause. (b) All 15 clean shaders pass with zero false positives. (c) Load-time verification takes under 1 ms per typical shader module.

## 4. Proposal C: Dual-Representation Sparse Voxel & Neural Irradiance Assets

**Novelty:** *Recombination of 2025–2026 rendering breakthroughs under Gaia's content-addressed reference rule.*

### Research insights

Two recent shifts stand out in 2025–2026 real-time rendering literature:

- **Sparse Voxel Rasterization (SVRaster / SVRecon, CVPR 2025):** Neural-free adaptive sparse voxel grids using dynamic Morton ordering and ray-direction sorting achieve >10× speedups over older neural voxel models, avoid the view-dependent "popping" artifacts of Gaussian Splatting, and integrate naturally with Marching Cubes and TSDF-fusion.
- **Neural Irradiance Volumes (NIV, early 2026):** Rather than storing massive cubic probe grids for diffuse global illumination, neural compression encodes adaptive irradiance fields into **1–5 MB per scene**, evaluating in ~1 ms at full HD without heavy ray-tracing denoisers.
- **Neural Geometry Set Compression (NeCGS, ICCV/arXiv):** Compresses large sets of 3D meshes by mapping irregular geometry into uniform 4D latent tensors (up to 900× compression), exploiting cross-asset redundancy.

### The core idea

In `.gpak` (`ADR 0007`), treat **explicit sparse voxels** (deterministic, geometry-accurate, ray/collision-queryable) as the **reference geometry/lighting asset** and optional **NIV / NeCGS latent representations** as derived, content-addressed **presentation accelerations** keyed by the BLAKE3 hash of the reference voxels plus trainer version.

If `gaia.coeus` is disabled or exceeds its frame-time budget, the frame cleanly falls back to the explicit sparse voxel / rasterized reference with **no asset rebuild required**, honoring `VISION.md` principle 3 (*every optimization has a reference*) and principle 7 (*nothing is silently substituted*).

## 5. Proposal D: CPU-Referenced Execution Graphs (`VK_AMDX_shader_enqueue`)

**Novelty:** *Concrete Vulkan realization of `VISION.md` §6.13 with a deterministic CPU oracle.*

Modern GPU-driven rendering benefits hugely from work graphs (shaders dynamically enqueuing other compute or mesh nodes without CPU round-trips). On Vulkan, this currently lives in AMD's experimental **`VK_AMDX_shader_enqueue`** extension (Execution Graph Pipelines, `vkCreateExecutionGraphPipelinesAMDX`, `vkCmdDispatchGraphAMDX`, including mesh nodes).

Because `VK_AMDX_shader_enqueue` is vendor-experimental and **not** universally available across Mesa/NVIDIA/Intel as of 2026, Gaia should model its frame/render graph purely as **data** in `gaia.hyperion` with two interchangeable executors:

1. **Deterministic CPU/multi-dispatch reference executor:** Emits standard Vulkan 1.3 indirect dispatches/draws (and a CPU dry-run mode for `gaia.metis` / `gaia.protocol` inspection). Works everywhere (including lavapipe in CI).
2. **Optional `VK_AMDX_shader_enqueue` backend:** Compiles the exact same graph nodes into execution-graph shader indices and node indices when hardware support is queried at runtime.

### Success test

- Express a hierarchical culling + variable-LOD mesh dispatch graph as pure data.
- **Pass criteria:** (a) Runs on lavapipe via the standard Vulkan 1.3 reference path. (b) Runs identically (within tolerance) on `VK_AMDX_shader_enqueue`-capable hardware when enabled. (c) Produces a structured execution trace showing node enqueue counts for both paths.

## 6. Research basis

- Native e-graphs in MLIR (`eqsat` dialect): [arXiv](https://arxiv.org) (native `eqsat` dialect for MLIR).
- Tensor/GPU kernel equality saturation (EquiForge, 2026): [arXiv](https://arxiv.org).
- Guided Equality Saturation & Optimism in Equality Saturation (PLDI 2026): [SIGPLAN PLDI 2026](https://www.sigplan.org), [Michel Steuwer](https://steuwer.info).
- Vulkan Execution Graphs (`VK_AMDX_shader_enqueue`, including mesh nodes): [Vulkan Specification](https://docs.vulkan.org), [AMD GPUOpen](https://gpuopen.com).
- Sparse Voxel Rasterization (SVRaster, CVPR 2025): [arXiv](https://arxiv.org).
- Neural Irradiance Volumes (NIV, 2026), SpNeRF (arXiv:2505.08191), and Neural Compression for 3D Geometry Sets (NeCGS): [arXiv](https://arxiv.org), [CVF Open Access](https://openaccess.thecvf.com).
- Dynamic GPU sparse grids (NanoVDB / voxel-sequential processing): [NVIDIA Developer](https://developer.nvidia.com).
- Certified compilation (CompCert model) & proof-carrying code applied to shader/SPIR-V pipelines: [Xavier Leroy / CompCert](https://xavierleroy.org), [Khronos SPIR-V](https://www.khronos.org/spir/).
