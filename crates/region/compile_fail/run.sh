#!/usr/bin/env bash
# Compile-fail check for EventStream freeze. Builds each fixture in a scratch workspace with gaia.region,
# asserts emit_after_freeze is accepted, and asserts emit_while_frozen is refused with live_view.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../../.." && pwd)"
blood="${BLOOD:-blood}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

toolchain="$(sed -n 's/.*toolchain: *"\([^"]*\)".*/\1/p' "$repo/workspace.blood")"
printf 'Workspace {\n    members: ["crates/*"],\n    toolchain: "%s",\n}\n' "$toolchain" > "$work/workspace.blood"
mkdir -p "$work/crates/region"
cp "$repo"/crates/region/*.blood "$work/crates/region/"

# build_case NAME: copies a fixture into the scratch workspace and checks the workspace, printing the output.
build_case() {
    local name="$1"
    mkdir -p "$work/crates/$name"
    cp "$here/$name/package.blood" "$here/$name/main.blood" "$work/crates/$name/"
    (cd "$work" && "$blood" check 2>&1) || return $?
}

rm -rf "$work/crates/emit_after_freeze" "$work/crates/emit_while_frozen"
status=0
echo "== control: emit_after_freeze (must be accepted)"
if ! out="$(build_case emit_after_freeze)"; then
    echo "$out"; echo "FAIL: the control was refused" >&2; status=1
else
    echo "$out"
fi
rm -rf "$work/crates/emit_after_freeze"

echo "== emit_while_frozen (must be refused)"
if out="$(build_case emit_while_frozen)"; then
    echo "$out"; echo "FAIL: emit while frozen was accepted" >&2; status=1
else
    echo "$out"
    if ! grep -q "live_view" <<< "$out"; then
        echo "FAIL: refused, but not with live_view" >&2; status=1
    else
        echo "PASS: refused with live_view"
    fi
fi
exit "$status"
