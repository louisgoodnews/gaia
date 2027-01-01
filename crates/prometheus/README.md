# gaia.prometheus: Vulkan bindings

Gaia's graphics bindings for Vulkan (ADR 0004), loaded at run time (ADR 0010). Nothing here links
`libvulkan` at build time.

## Files

| File | Written by | Contents |
|---|---|---|
| `vk_enums.blood` | `tools/vkgen` (generated) | VkResult codes, and the structure-type values the subset uses |
| `vk_<struct>.blood`, `vk_zero_<struct>.blood` | `tools/vkgen` (generated) | One file per struct in the subset, laid out as C does on x86-64, with its size and a zeroed constructor |
| `vk_calls.blood` | `tools/vkgen` (generated) | The raw `@indirect` declarations, and one typed wrapper per command |
| `loader.blood` | hand-written | Opens `libvulkan.so.1`, resolves entry points through `vkGetInstanceProcAddr`, and the error type |
| `lib.blood` | hand-written | The header version |
| `loader_tests.blood` | hand-written | Integration tests against the installed loader |

The generated files say so in their first line. Do not edit them. Change `tools/vkgen` and regenerate.

## Smoke test

`smoke_tests.blood` requires a standard Vulkan 1.3-or-newer loader and physical device, explicitly requests Vulkan 1.3, creates a validated instance, a device and a graphics queue on the installed driver, then destroys them. Run it with `blood test crates/prometheus --show-output` to see the driver identity. It needs a Vulkan driver on the machine; without one, the gate's test step fails.

## Addresses of Blood arrays

C code needs an address for pointer members, such as a list of layer names. `loader.blood` takes that address with libc's `memmove`, called with zero bytes: it copies nothing and returns its destination. The array must stay alive until the C call returns; `keep` holds it to the end of the block. This uses `memmove` in addition to the `dlopen`/`dlsym` route ADR 0010 names.

## Regenerate

    blood run tools/vkgen -- crates/prometheus/spec/vk.xml crates/prometheus

The gate checks that the files are current: `blood run tools/vkgen -- ... --check` fails on any difference.

## The subset

The generator emits only the commands listed in `tools/vkgen/subset.blood`: instance version, create and destroy
instance, enumerate physical devices, queue-family properties, properties, and device creation with its queue
(`vkCreateDevice`, `vkDestroyDevice`, `vkGetDeviceQueue`). Adding a command means adding its name there, and its
structs to `subset_structs`. A parameter or type the generator does not know is a refusal, never a guess.
Device-level layers are not set: instance layers apply to the device in Vulkan 1.3, so the device is created under
the validation layer that the instance enables.

## Spec

`spec/vk.xml` is the Khronos Vulkan API registry, copyright The Khronos Group Inc., licensed Apache-2.0 OR MIT
(the header of the file). Fetched from `KhronosGroup/Vulkan-Docs` (`xml/vk.xml`, main branch) on 2027-01-01.
Header version 372. SHA-256: `ec7694a94dfec1d95a09b36b1c8e158d965768b6770b632be89bb3d9b8b7aff3`.
