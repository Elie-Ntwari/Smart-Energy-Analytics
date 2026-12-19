# Lance Postgres + Kestra + Streamlit et affiche les URLs.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "=== Smart Energy Analytics — démarrage ===" -ForegroundColor Cyan
docker compose up -d --build
Write-Host ""
Write-Host "Services :" -ForegroundColor Green
Write-Host "  Kestra    : http://localhost:8080"
Write-Host "  Streamlit : http://localhost:8501"
Write-Host ""
Write-Host "Suite : importer orchestration/flows dans Kestra (namespace sea),"
Write-Host "        puis 06_pipeline_full (allow_download=true la 1re fois)."
