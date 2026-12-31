param(
    [Parameter(Position = 0)]
    [string]$Target = ".",

    [Parameter()]
    [string]$OutDir = ".",

    [Parameter()]
    [switch]$Quick
)

$ErrorActionPreference = "Stop"

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    $python = Get-Command python3 -ErrorAction SilentlyContinue
}
if (-not $python) {
    Write-Error "Python 3 is required to run phase0_audit.py."
    exit 1
}

$scriptPath = Join-Path $PSScriptRoot "phase0_audit.py"
$argsList = @($scriptPath, $Target, "--out-dir", $OutDir)
if ($Quick) {
    $argsList += "--quick"
}

& $python.Source @argsList
exit $LASTEXITCODE
