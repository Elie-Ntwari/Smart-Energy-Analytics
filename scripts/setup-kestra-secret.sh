#!/usr/bin/env bash
# Encode la clé JSON GCP en Base64 et met à jour SECRET_GCP_CREDS dans .env
# Compatible Kestra OS : SECRET_GCP_CREDS → secret('GCP_CREDS')
# N'affiche jamais le contenu de la clé. Base64 ≠ chiffrement.
# Capstone UPC-FASI | Groupe 4 | 2026

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENV_FILE="${1:-$REPO_ROOT/.env}"

if [[ ! -f "$ENV_FILE" ]]; then
  echo "[setup-kestra-secret] .env introuvable — copiez .env.example vers .env d'abord."
  exit 1
fi

# Lit GCP_CREDENTIALS_PATH sans sourcer tout le .env
CRED_PATH="$(grep -E '^\s*GCP_CREDENTIALS_PATH\s*=' "$ENV_FILE" | tail -n1 | cut -d= -f2- | tr -d '\"' | tr -d "'" | xargs || true)"

if [[ -z "${CRED_PATH}" ]]; then
  echo "[setup-kestra-secret] GCP_CREDENTIALS_PATH vide dans .env."
  exit 1
fi

if [[ ! -f "$CRED_PATH" ]]; then
  echo "[setup-kestra-secret] Fichier credentials introuvable (chemin masqué)."
  exit 1
fi

# Valide JSON (python) sans l'afficher
python3 -c "import json,sys; json.load(open(sys.argv[1], encoding='utf-8'))" "$CRED_PATH"

# Base64 sans wrapping (Linux: -w0 ; macOS: base64 sans wrap par défaut sur stdin)
if base64 --help 2>&1 | grep -q -- '-w'; then
  B64="$(base64 -w0 < "$CRED_PATH")"
else
  B64="$(base64 < "$CRED_PATH" | tr -d '\n')"
fi

TMP="$(mktemp)"
if grep -qE '^\s*SECRET_GCP_CREDS\s*=' "$ENV_FILE"; then
  # Remplace la ligne existante
  awk -v b64="$B64" '
    BEGIN { done=0 }
    /^\s*SECRET_GCP_CREDS\s*=/ { print "SECRET_GCP_CREDS=" b64; done=1; next }
    { print }
    END { if (!done) print "SECRET_GCP_CREDS=" b64 }
  ' "$ENV_FILE" > "$TMP"
else
  cat "$ENV_FILE" > "$TMP"
  printf '\n# Généré automatiquement — ne pas éditer à la main\nSECRET_GCP_CREDS=%s\n' "$B64" >> "$TMP"
fi

mv "$TMP" "$ENV_FILE"
echo "[setup-kestra-secret] SECRET_GCP_CREDS mis à jour (valeur masquée)."
echo "[setup-kestra-secret] Redémarrez Kestra : docker compose up -d kestra"
echo "[setup-kestra-secret] Dans les flows : {{ secret('GCP_CREDS') }}"
