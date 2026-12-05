# Recordable synthetic demo for Phase 2 promotion (no hardware).
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
$repoRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location $repoRoot
uv run python scripts/promo/sixty_second_synthetic.py
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
