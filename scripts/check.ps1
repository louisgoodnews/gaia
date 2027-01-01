# The local CI gate, for PowerShell. Runs scripts/ci/ci.py, which holds every check that must
# pass before a change is merged. Pass the same arguments, for example -List or --only format.
# Works in Windows PowerShell 5.1 and in PowerShell 7 and later.
#
# Usage (from the repository root):
#     powershell -ExecutionPolicy Bypass -File scripts/check.ps1
# or, with PowerShell 7:
#     pwsh scripts/check.ps1

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

Set-Location -LiteralPath (Join-Path $PSScriptRoot '..')

# Windows often has a `python` launcher without `python3`, and `python3` may be a Store stub that
# fails when run. Pick the first candidate that actually runs. $env:PYTHON overrides the search.
function Resolve-Python {
    if ($env:PYTHON) { return $env:PYTHON }
    foreach ($candidate in 'python3', 'python') {
        # -All returns every executable of that name on PATH. Test each one on its own, so
        # $command.Source is a single path, not several joined together.
        $commands = Get-Command $candidate -CommandType Application -All -ErrorAction SilentlyContinue
        foreach ($command in $commands) {
            # The Store stub writes an error and stops with a terminating error under
            # $ErrorActionPreference = 'Stop'. Treat that as "does not run" and try the next one.
            $works = $false
            try {
                & $command.Source -c 'import sys' *> $null
                $works = ($LASTEXITCODE -eq 0)
            } catch {
                $works = $false
            }
            if ($works) { return $command.Source }
        }
    }
    throw 'Python 3 was not found. Install it, or set $env:PYTHON to the interpreter.'
}

$python = Resolve-Python

# Passes the arguments on. The runner's exit status becomes this script's, so a failed check fails
# the caller too.
& $python scripts/ci/ci.py @args
exit $LASTEXITCODE
