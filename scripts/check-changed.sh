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

# Blood files that still exist. A change to a manifest or to project.toml can affect other
# packages, so it widens the check to the whole workspace.
blood_files=()
workspace_wide=false
run_python_planning=false
run_python_source=false
run_python_agents=false
run_planning_unit=false
run_source_unit=false
run_agents_unit=false

while IFS= read -r path; do
    [ -z "$path" ] && continue

    case "$path" in
        *.blood) [ -f "$path" ] && blood_files+=("$path") ;;
    esac
    case "$path" in
        workspace.blood|*/package.blood|project.toml) workspace_wide=true ;;
    esac

    case "$path" in
        *.blood|scripts/source/*) run_python_source=true ;;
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

if [ "$workspace_wide" = true ]; then
    echo "==> blood check (workspace: a manifest changed)"
    blood check
    echo "==> blood test (workspace: a manifest changed)"
    blood test
elif [ ${#blood_files[@]} -gt 0 ]; then
    echo "==> blood lint (changed files)"
    blood lint "${blood_files[@]}"
    echo "==> blood check (changed files)"
    blood check "${blood_files[@]}"
    echo "==> blood test (changed files and the tests that reach them)"
    blood test "${blood_files[@]}"
fi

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
