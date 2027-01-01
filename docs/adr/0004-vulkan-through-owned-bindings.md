# 0004. Vulkan through bindings Gaia generates and owns

- **Status:** accepted. Decision record: [DEC-004](../decisions/DEC-004-vulkan-through-owned-bindings.md).

## Context

Linux has one open graphics stack that every target driver implements: Vulkan, through the Khronos loader. OpenGL is
in maintenance, and WebGPU-native depends on external implementations (wgpu-native, Dawn) that Gaia would have to
adopt. Mesh shaders are needed for GPU-driven rendering. Mesa (ANV, RADV, NVK) and NVIDIA's proprietary driver are
the drivers that matter on Arch.

## Decision

Gaia calls Vulkan directly.

- Gaia generates its Vulkan bindings from the Khronos `vk.xml` registry with a generator written in Blood, and checks
  the generated output into `crates/prometheus`. Only the subset Gaia uses is wrapped.
- The loader is loaded at run time: `dlopen("libvulkan.so.1")` and `dlsym` from libc, declared as an `extern service`.
  Gaia resolves everything through `vkGetInstanceProcAddr`. Link-time linking is not used (see Verified).
- Mesh shaders (`VK_EXT_mesh_shader`) are feature-gated: the renderer queries the feature and falls back to the
  reference path when it is absent.
- Validation layers run in CI. Synchronisation is explicit and small.
- Tests run on Mesa and on NVIDIA's proprietary driver on Arch.

## Consequences

Easier: one owned graphics path, readable in the repository, and no external renderer to track.

Harder: Vulkan is large and verbose, and hand-written synchronisation is a real source of bugs. Driver behaviour
differs between vendors, so both drivers must be tested. A later WebGPU or browser backend stays possible, but it is
a separate ADR. The loader ignores override variables such as `VK_DRIVER_FILES` in setuid programs; Gaia documents this.

## Verified

TASK-004 (Blood 0.0.24, Arch-like sandbox, loader 1.3.275).
- Linking by name fails: only `libvulkan.so.1` is installed, with no `libvulkan.so` development link, and the manifest
  refuses `-l:` flags and versioned names in `libs` and `ld_flags`.
- Runtime loading works. `dlopen` and `dlsym` from libc need no link flags. Calling a resolved address uses an
  `@indirect` extern service inside `provide { std.Unsafe }`. `vkEnumerateInstanceVersion` returned `rc=0` (VK_SUCCESS)
  and API version 1.3.

Probes are in the scratchpad, not the repository.
