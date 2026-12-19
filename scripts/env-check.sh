#!/usr/bin/env bash
# Vérifie les variables critiques du .env sans afficher de secrets.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENV_FILE="$REPO_ROOT/.env"

if [[ ! -f "$ENV_FILE" ]]; then
  echo "FAIL: .env manquant — cp .env.example .env"
  exit 1
fi

get_var() {
  local key="$1"
  grep -E "^\s*${key}\s*=" "$ENV_FILE" | tail -n1 | cut -d= -f2- | tr -d '"' | tr -d "'" | xargs || true
}

REQUIRED=(
  GCP_PROJECT_ID
  GCP_PROJECT_NUMBER
  GCP_REGION
  GCP_LOCATION
  GCP_BUCKET_NAME
  BQ_RAW_DATASET
  BQ_SILVER_DATASET
  BQ_GOLD_DATASET
)

OPTIONAL=(GCP_CREDENTIALS_PATH SECRET_GCP_CREDS GOOGLE_APPLICATION_CREDENTIALS)

fail=0
for k in "${REQUIRED[@]}"; do
  v="$(get_var "$k")"
  if [[ -z "$v" ]]; then
    echo "FAIL: $k manquant"
    fail=1
  else
    echo "OK: $k"
  fi
done

for k in "${OPTIONAL[@]}"; do
  v="$(get_var "$k")"
  if [[ -z "$v" ]]; then
    echo "WARN: $k vide — à renseigner avant Terraform / Kestra / dashboard"
  else
    echo "OK: $k (valeur masquée)"
  fi
done

[[ "$fail" -eq 0 ]] || exit 1
echo "env-check terminé."
