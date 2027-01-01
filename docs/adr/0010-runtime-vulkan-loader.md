# 0010. Load the Vulkan loader at run time

- **Status:** accepted. Supersedes [ADR 0004](0004-vulkan-through-owned-bindings.md) in its loader decision only. Decision record: [DEC-011](../decisions/DEC-011-runtime-vulkan-loader.md).

## Context

ADR 0004 chose Vulkan through bindings Gaia owns, and said the loader would be linked as `libvulkan.so.1`, with `dlopen`
as the fallback if linking failed. TASK-004 tested both routes on Blood 0.0.24:

- Linking by name fails in the sandbox. Only `libvulkan.so.1` is installed, with no unversioned `libvulkan.so`. The
  manifest refuses `-l:` flags and versioned library names in `libs` and `ld_flags`.
- Runtime loading works. `dlopen` and `dlsym` from libc need no link flags. Calling the resolved
  `vkEnumerateInstanceVersion` through an `@indirect` extern service, inside `provide { std.Unsafe }`, returned VK_SUCCESS
  and API 1.3 on loader 1.3.275.

DEC-008 accepted the runtime route as the permanent default, with conditions.

## Decision

1. Gaia loads `libvulkan.so.1` at run time with `dlopen` and `dlsym` from libc, declared as an `extern service`.
2. Gaia resolves everything else through `vkGetInstanceProcAddr`.
3. Calls through resolved addresses use `@indirect` extern services, and exist only inside `provide { std.Unsafe }`, in
   one module of `crates/prometheus`. The `std.Unsafe` grant is scoped to that crate.
4. Each resolved pointer is wrapped in a typed, generated function before it leaves that module. A `dlsym` result of 0 is
   a typed missing-symbol error, and `dlerror` is drained on every miss.
5. The generator emits every `@indirect` signature from `vk.xml`, with a test per entry point that checks it.
6. Link-time linking is not used. It may be added later only as an optional build mode that costs nothing extra.

The rest of ADR 0004 stands: the bindings are generated and checked in, mesh shaders are feature-gated, validation layers
run in CI, and the tests run on Mesa and NVIDIA on Arch.

## Consequences

Easier: one path covers Mesa and NVIDIA, since both sit behind the same `libvulkan.so.1`. A missing loader is a typed
error, not a load failure.

Harder: the `std.Unsafe` surface is real and must be kept small and reviewed. The route depends on the loader being
present at run time.

Not yet verified: that the probe holds when called from a non-entry function, which the `std/ffi` rule on non-`@indirect`
declarations in `needs` may require (DEC-008, condition 4). Whether the NVIDIA driver installs its own `libvulkan.so.1`
or only ICD JSON, and which Arch package provides the unversioned `libvulkan.so` symlink.
