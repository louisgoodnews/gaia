#!/usr/bin/env bash
# Compile-fail check for EventCtx stream capabilities. Builds each fixture in a scratch workspace with
# gaia.region and gaia.themis, asserting undeclared_stream_read and undeclared_stream_write are refused.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../../.." && pwd)"
blood="${BLOOD:-blood}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

toolchain="$(sed -n 's/.*toolchain: *"\([^"]*\)".*/\1/p' "$repo/workspace.blood")"
printf 'Workspace {\n    members: ["crates/*"],\n    toolchain: "%s",\n}\n' "$toolchain" > "$work/workspace.blood"
mkdir -p "$work/crates/region" "$work/crates/themis"
cp "$repo"/crates/region/*.blood "$work/crates/region/"
cp "$repo"/crates/themis/*.blood "$work/crates/themis/"

# build_case NAME: copies a fixture into the scratch workspace and checks the workspace, printing the output.
build_case() {
    local name="$1"
    mkdir -p "$work/crates/$name"
    cp "$here/$name/package.blood" "$here/$name/main.blood" "$work/crates/$name/"
    (cd "$work" && "$blood" check 2>&1) || return $?
}

status=0
for case_name in undeclared_stream_read undeclared_stream_write; do
    rm -rf "$work/crates/$case_name"
    echo "== $case_name (must be refused)"
    if out="$(build_case "$case_name")"; then
        echo "$out"; echo "FAIL: $case_name was accepted" >&2; status=1
    else
        echo "$out"
        if ! grep -q "type_mismatch" <<< "$out"; then
            echo "FAIL: $case_name refused, but not with type_mismatch" >&2; status=1
        else
            echo "PASS: $case_name refused with type_mismatch"
        fi
    fi
    rm -rf "$work/crates/$case_name"
done
exit "$status"
