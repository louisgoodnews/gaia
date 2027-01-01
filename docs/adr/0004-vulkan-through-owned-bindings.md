# 0004. Vulkan through bindings Gaia generates and owns

- **Status:** superseded in its loader decision by [ADR 0010](0010-runtime-vulkan-loader.md). The rest stands. Decision record: [DEC-004](../decisions/DEC-004-vulkan-through-owned-bindings.md).

## Context

Linux has one open graphics stack that every target driver implements: Vulkan, through the Khronos loader. OpenGL is
in maintenance, and WebGPU-native depends on external implementations (wgpu-native, Dawn) that Gaia would have to
adopt. Mesh shaders are needed for GPU-driven rendering. Mesa (ANV, RADV, NVK) and NVIDIA's proprietary driver are
the drivers that matter on Arch.

## Decision

Gaia calls Vulkan directly.

- Gaia generates its Vulkan bindings from the Khronos `vk.xml` registry with a generator written in Blood, and checks
  the generated output into `crates/prometheus`. Only the subset Gaia uses is wrapped.
- The loader is `libvulkan.so.1`. Gaia needs only `vkGetInstanceProcAddr` and resolves the rest through it. If Blood's
  FFI cannot link it cleanly, `dlopen` is the fallback, after TASK-004 confirms which one works.
- Mesh shaders (`VK_EXT_mesh_shader`) are feature-gated: the renderer queries the feature and falls back to the
  reference path when it is absent.
- Validation layers run in CI. Synchronisation is explicit and small.
- Tests run on Mesa and on NVIDIA's proprietary driver on Arch.

## Consequences

Easier: one owned graphics path, readable in the repository, and no external renderer to track.

Harder: Vulkan is large and verbose, and hand-written synchronisation is a real source of bugs. Driver behaviour
differs between vendors, so both drivers must be tested. A later WebGPU or browser backend stays possible, but it is
a separate ADR. The loader ignores override variables such as `VK_DRIVER_FILES` in setuid programs; Gaia documents this.
