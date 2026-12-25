param(
    [switch]$VerifyOnly
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

Write-Host "=== [1/4] Initializing & Migrating Style Points Database ===" -ForegroundColor Cyan
python -c "from backend.app import StylePointApp; from backend.config import load_settings; app = StylePointApp(load_settings()); print('DB engine:', app.db.engine)"
if ($LASTEXITCODE -ne 0) { throw "Database initialization failed" }

Write-Host "=== [2/4] Running Static Security Audit ===" -ForegroundColor Cyan
$hits = Select-String -Path 'frontend\*.js','frontend\*.html','backend\*.py','server.py','scripts\*.py' -Pattern '\.(innerHTML|outerHTML)\s*=|\beval\s*\(|document\.write\s*\(|subprocess\.|shell\s*=\s*True|pickle\.loads?|yaml\.load\(' -AllMatches
if ($hits) {
    $hits | ForEach-Object { Write-Host $_.ToString() -ForegroundColor Red }
    throw "Unsafe sink detected by security audit!"
}
Write-Host "Security sink audit clean (0 hits)." -ForegroundColor Green

Write-Host "=== [3/4] Running Security & API Test Suite ===" -ForegroundColor Cyan
python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "Automated test suite failed!" }

if ($VerifyOnly) {
    Write-Host "=== Automation verification complete ===" -ForegroundColor Green
    exit 0
}

Write-Host "=== [4/4] Launching Live Style Points Server ===" -ForegroundColor Cyan
python -u server.py
