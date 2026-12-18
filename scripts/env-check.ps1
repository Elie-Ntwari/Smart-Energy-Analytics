<#
.SYNOPSIS
  Vérifie la présence des variables critiques dans .env (sans afficher de secrets).
#>
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$EnvFile = Join-Path $RepoRoot ".env"

if (-not (Test-Path $EnvFile)) {
    Write-Host "FAIL: .env manquant — Copy-Item .env.example .env"
    exit 1
}

$required = @(
    "GCP_PROJECT_ID",
    "GCP_PROJECT_NUMBER",
    "GCP_REGION",
    "GCP_LOCATION",
    "GCP_BUCKET_NAME",
    "BQ_RAW_DATASET",
    "BQ_SILVER_DATASET",
    "BQ_GOLD_DATASET"
)

$optionalWarn = @("GCP_CREDENTIALS_PATH", "SECRET_GCP_CREDS", "GOOGLE_APPLICATION_CREDENTIALS")

$map = @{}
Get-Content $EnvFile -Encoding UTF8 | ForEach-Object {
    if ($_ -match '^\s*#' -or $_.Trim() -eq "") { return }
    if ($_ -match '^\s*([A-Za-z0-9_]+)\s*=\s*(.*)$') {
        $map[$Matches[1]] = $Matches[2].Trim().Trim('"')
    }
}

$fail = $false
foreach ($k in $required) {
    if (-not $map.ContainsKey($k) -or [string]::IsNullOrWhiteSpace($map[$k])) {
        Write-Host "FAIL: $k manquant"
        $fail = $true
    } else {
        Write-Host "OK: $k"
    }
}

foreach ($k in $optionalWarn) {
    if (-not $map.ContainsKey($k) -or [string]::IsNullOrWhiteSpace($map[$k])) {
        Write-Host "WARN: $k vide — à renseigner avant Terraform apply / Kestra / dashboard"
    } else {
        Write-Host "OK: $k (valeur masquée)"
    }
}

if ($fail) { exit 1 }
Write-Host "env-check terminé."
exit 0
