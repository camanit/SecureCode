param(
    [switch]$IncludeCli
)

$ErrorActionPreference = "Stop"

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Error "Python 3 is required."
    exit 1
}

$repoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $repoRoot

try {
    & $python.Source -m PyInstaller --version | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[INFO] Installing PyInstaller..."
        & $python.Source -m pip install pyinstaller
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }

    Write-Host "[INFO] Building SecureCodeAudit.exe (Desktop GUI)..."
    & $python.Source -m PyInstaller `
        --noconfirm `
        --clean `
        --onefile `
        --windowed `
        --name "SecureCodeAudit" `
        --paths "scripts" `
        --add-data "templates;templates" `
        "scripts/securecode_gui.py"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    if ($IncludeCli) {
        Write-Host "[INFO] Building SecureCodeAuditCLI.exe (CLI)..."
        & $python.Source -m PyInstaller `
            --noconfirm `
            --clean `
            --onefile `
            --console `
            --name "SecureCodeAuditCLI" `
            "scripts/phase0_audit.py"
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }

    Write-Host "[OK] Build selesai! File .exe tersedia di: $(Join-Path $repoRoot 'dist')"
}
finally {
    Pop-Location
}
