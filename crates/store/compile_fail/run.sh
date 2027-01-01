#!/usr/bin/env bash
# Compile-fail check for the freeze. Builds each fixture in a scratch workspace with a copy of gaia.store, then asserts the
# checker refuses write_in_phase (with a live_view error) and accepts write_after_phase. Prints the refusal text.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../../.." && pwd)"
blood="${BLOOD:-blood}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

toolchain="$(sed -n 's/.*toolchain: *"\([^"]*\)".*/\1/p' "$repo/workspace.blood")"
printf 'Workspace {\n    members: ["crates/*"],\n    toolchain: "%s",\n}\n' "$toolchain" > "$work/workspace.blood"
mkdir -p "$work/crates/store"
cp "$repo"/crates/store/*.blood "$work/crates/store/"

# build_case NAME: copies a fixture into the scratch workspace and checks the workspace, printing the output.
build_case() {
    local name="$1"
    mkdir -p "$work/crates/$name"
    cp "$here/$name/package.blood" "$here/$name/main.blood" "$work/crates/$name/"
    (cd "$work" && "$blood" check 2>&1) || return $?
}

rm -rf "$work/crates/write_after_phase" "$work/crates/write_in_phase"
status=0
echo "== control: write_after_phase (must be accepted)"
if ! out="$(build_case write_after_phase)"; then
    echo "$out"; echo "FAIL: the control was refused" >&2; status=1
else
    echo "$out"
fi
rm -rf "$work/crates/write_after_phase"

echo "== write_in_phase (must be refused)"
if out="$(build_case write_in_phase)"; then
    echo "$out"; echo "FAIL: the write inside the frozen phase was accepted" >&2; status=1
else
    echo "$out"
    if ! grep -q "live_view" <<< "$out"; then
        echo "FAIL: refused, but not with live_view" >&2; status=1
    else
        echo "PASS: refused with live_view"
    fi
fi
exit "$status"
