#!/usr/bin/env bash
# Runs the checks only over the files that changed, for use while you work.
# The full workspace check, scripts/check.sh, is run before a commit, not during work.
#
# Usage: scripts/check-changed.sh [BASE]
#   BASE is the git revision to compare with. It defaults to HEAD, which covers uncommitted
#   changes and new untracked files.
#
# Runs under bash on Linux and macOS, and under Git Bash or WSL on Windows.
set -euo pipefail

cd "$(dirname "$0")/.."

BASE="${1:-HEAD}"
# The project name comes from project.toml, the one place it is set.
ROOT_PACKAGE=$(sed -n 's/^name = "\(.*\)"/\1/p' project.toml | head -1)

# Windows installs often provide only `python`, so fall back to it when `python3` is missing.
PYTHON="${PYTHON:-$(command -v python3 || command -v python)}"

# Changed paths: tracked files that differ from BASE, deleted files included, plus new untracked files.
changed=$(
    {
        git diff --name-only "$BASE" --
        git ls-files --others --exclude-standard
    } | sort -u
)

if [ -z "$changed" ]; then
    echo "No changed files relative to $BASE. Nothing to check."
    exit 0
fi

echo "Changed files relative to $BASE:"
echo "$changed" | sed 's/^/  /'

# Packages to check, added once each. Expanding an empty array needs the ${arr[@]+...} form on old bash.
packages=()
add_package() {
    local existing
    for existing in ${packages[@]+"${packages[@]}"}; do
        [ "$existing" = "$1" ] && return 0
    done
    packages+=("$1")
}

# Prints the package name declared in a crate's Cargo.toml, or nothing when the crate is gone.
crate_name() {
    sed -n 's/^name = "\(.*\)"/\1/p' "$1/Cargo.toml" 2>/dev/null | head -1 || true
}

rust_files=()
run_python_planning=false
run_python_source=false
run_python_agents=false
run_planning_unit=false
run_source_unit=false
run_agents_unit=false
all_members=false

while IFS= read -r path; do
    [ -z "$path" ] && continue

    case "$path" in
        *.rs) [ -f "$path" ] && rust_files+=("$path") ;;
    esac

    case "$path" in
        crates/*/*)
            rest="${path#crates/}"
            name=$(crate_name "crates/${rest%%/*}")
            if [ -n "$name" ]; then add_package "$name"; fi
            ;;
        Cargo.toml|Cargo.lock|project.toml|rust-toolchain.toml|rustfmt.toml|.cargo/*)
            # Workspace-wide settings affect every crate.
            all_members=true
            ;;
        src/*|tests/*|examples/*|benches/*)
            add_package "$ROOT_PACKAGE"
            ;;
    esac

    case "$path" in
        *.rs|docs/src/*|scripts/source/*) run_python_source=true ;;
    esac
    case "$path" in
        docs/planning/*|scripts/planning/*) run_python_planning=true ;;
    esac
    case "$path" in
        docs/agents/*|scripts/agents/*) run_python_agents=true ;;
    esac
    case "$path" in
        scripts/planning/*) run_planning_unit=true ;;
        scripts/source/*) run_source_unit=true ;;
        scripts/agents/*) run_agents_unit=true ;;
    esac
done <<< "$changed"

if [ "$all_members" = true ]; then
    add_package "$ROOT_PACKAGE"
    for crate_dir in crates/*/; do
        name=$(crate_name "${crate_dir%/}")
        if [ -n "$name" ]; then add_package "$name"; fi
    done
fi

if [ ${#rust_files[@]} -gt 0 ]; then
    echo "==> rustfmt (changed files)"
    rustfmt --edition 2024 --check "${rust_files[@]}"
fi

for package in ${packages[@]+"${packages[@]}"}; do
    echo "==> clippy -p $package"
    cargo clippy -p "$package" --all-targets --all-features -- -D warnings
    echo "==> test -p $package"
    cargo test -p "$package" --all-features
done

if [ "$run_python_planning" = true ]; then
    echo "==> planning check"
    "$PYTHON" scripts/planning/planning.py check
fi
if [ "$run_planning_unit" = true ]; then
    echo "==> planning unit tests"
    "$PYTHON" -m unittest discover -s scripts/planning -p 'test_*.py'
fi

if [ "$run_python_source" = true ]; then
    echo "==> source check"
    "$PYTHON" scripts/source/check_source.py
fi
if [ "$run_source_unit" = true ]; then
    echo "==> source unit tests"
    "$PYTHON" -m unittest discover -s scripts/source -p 'test_*.py'
fi

if [ "$run_python_agents" = true ]; then
    echo "==> forum lint"
    "$PYTHON" scripts/agents/forum.py lint
fi
if [ "$run_agents_unit" = true ]; then
    echo "==> agent script unit tests"
    "$PYTHON" -m unittest discover -s scripts/agents -p 'test_*.py'
fi

echo "Changed-file checks passed. Run scripts/check.sh before you commit."
