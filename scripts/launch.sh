#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "=== Smart Energy Analytics — démarrage ==="
docker compose up -d --build
echo ""
echo "Services :"
echo "  Kestra    : http://localhost:8080"
echo "  Streamlit : http://localhost:8501"
echo ""
echo "Suite : importer orchestration/flows dans Kestra (namespace sea),"
echo "        puis 06_pipeline_full (allow_download=true la 1re fois)."
