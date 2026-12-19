<#
.SYNOPSIS
  Encode la clé JSON GCP en Base64 et met à jour SECRET_GCP_CREDS dans .env

.DESCRIPTION
  Compatible Kestra Open Source : variables SECRET_* décodées au démarrage,
  accessibles via secret('GCP_CREDS') dans les flows (sans le préfixe SECRET_).

  - Ne journalise JAMAIS le contenu de la clé ni le Base64
  - Écrit .env en UTF-8 sans BOM
  - Base64 n'est PAS un chiffrement

.NOTES
  Capstone UPC-FASI | Groupe 4 | 2026
#>

[CmdletBinding()]
param(
    [string]$EnvFile = "",
    [switch]$Quiet
)

$ErrorActionPreference = "Stop"

function Write-Info([string]$Message) {
    if (-not $Quiet) { Write-Host "[setup-kestra-secret] $Message" }
}

# Racine du dépôt = parent de scripts/
$RepoRoot = Split-Path -Parent $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($EnvFile)) {
    $EnvFile = Join-Path $RepoRoot ".env"
}

if (-not (Test-Path -LiteralPath $EnvFile)) {
    throw "Fichier .env introuvable : $EnvFile — copiez .env.example vers .env d'abord."
}

# --- Lire GCP_CREDENTIALS_PATH depuis .env (sans charger tout en variables d'env système)
$credPath = $null
Get-Content -LiteralPath $EnvFile -Encoding UTF8 | ForEach-Object {
    $line = $_.Trim()
    if ($line -match '^\s*#' -or $line -eq "") { return }
    if ($line -match '^\s*GCP_CREDENTIALS_PATH\s*=\s*(.*)$') {
        $credPath = $Matches[1].Trim().Trim('"').Trim("'")
    }
}

if ([string]::IsNullOrWhiteSpace($credPath)) {
    throw "GCP_CREDENTIALS_PATH est vide dans .env. Indiquez le chemin Windows absolu vers votre JSON SA."
}

if (-not (Test-Path -LiteralPath $credPath)) {
    throw "Fichier credentials introuvable : (chemin masqué). Vérifiez GCP_CREDENTIALS_PATH."
}

# --- Valider JSON sans afficher le contenu
try {
    $raw = [System.IO.File]::ReadAllText($credPath)
    $null = $raw | ConvertFrom-Json
} catch {
    throw "Le fichier credentials n'est pas un JSON valide (détails masqués)."
}

# --- Base64 sans wrapping (compatible Kestra)
$bytes = [System.Text.Encoding]::UTF8.GetBytes($raw)
$b64 = [Convert]::ToBase64String($bytes)
# Effacer la copie en clair de la mémoire managée autant que possible
$raw = $null

# --- Mettre à jour ou ajouter SECRET_GCP_CREDS
$lines = [System.Collections.Generic.List[string]]::new()
$updated = $false
Get-Content -LiteralPath $EnvFile -Encoding UTF8 | ForEach-Object {
    if ($_ -match '^\s*SECRET_GCP_CREDS\s*=') {
        $lines.Add("SECRET_GCP_CREDS=$b64")
        $updated = $true
    } else {
        $lines.Add($_)
    }
}
if (-not $updated) {
    $lines.Add("")
    $lines.Add("# Généré automatiquement — ne pas éditer à la main")
    $lines.Add("SECRET_GCP_CREDS=$b64")
}

# UTF-8 sans BOM
$utf8NoBom = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllLines($EnvFile, $lines.ToArray(), $utf8NoBom)

$b64 = $null
Write-Info "SECRET_GCP_CREDS mis à jour dans .env (valeur masquée)."
Write-Info "Redémarrez Kestra ,s'il est en cours d'exécution, pour charger le secret : docker compose up -d kestra"
Write-Info "Dans les flows : {{ secret('GCP_CREDS') }}"
exit 0
