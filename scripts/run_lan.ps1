$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

$env:HOST = "0.0.0.0"
if (-not $env:PORT) { $env:PORT = "8000" }

Write-Host "Starting Style Points for THIS PC + OTHER SYSTEMS / MOBILES on same Wi-Fi..." -ForegroundColor Cyan
Write-Host "Local PC URL : http://127.0.0.1:$($env:PORT)/" -ForegroundColor Green

$ips = ipconfig | Select-String 'IPv4' | ForEach-Object {
    if ($_ -match ':\s*([0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)') { $matches[1] }
} | Where-Object { $_ -ne '127.0.0.1' }

foreach ($ip in $ips) {
    Write-Host "Mobile / LAN : http://${ip}:$($env:PORT)/" -ForegroundColor Yellow
}

python -u server.py
