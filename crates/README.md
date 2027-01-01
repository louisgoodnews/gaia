# Libraries

Each folder here is a library package, named `<project>.<part>` in its `package.blood`, and listed as a
member in the root `workspace.blood`. Its public items live in `lib.blood`, its tests in `lib_tests.blood` (or in a `*_tests.blood` file for each part).
`prometheus` also holds generated Vulkan bindings; see [crates/prometheus/README.md](prometheus/README.md).
`theia` holds generated Wayland client bindings and the evdev gamepad parsers; see [crates/theia/README.md](theia/README.md).
The rules for packages are in [docs/rules/blood.md](../docs/rules/blood.md#packages-and-workspace).
