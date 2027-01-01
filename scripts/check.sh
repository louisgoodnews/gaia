#!/usr/bin/env bash
# The local CI gate, for Bash. Runs scripts/ci/ci.py, which holds every check that must pass
# before a change is merged. Pass the same arguments, for example --list or --only format.
# Runs under bash on Linux and macOS, and under Git Bash or WSL on Windows.
set -euo pipefail

cd "$(dirname "$0")/.."

# Windows installs often provide only `python`, so fall back to it when `python3` is missing.
PYTHON="${PYTHON:-$(command -v python3 || command -v python)}"

exec "$PYTHON" scripts/ci/ci.py "$@"
