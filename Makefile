# =============================================================================
# Smart Energy Analytics — Makefile
# Capstone UPC-FASI | Groupe 4 | 2026
# Pipeline ELT = Kestra (pas ici)
# =============================================================================

ifeq ($(OS),Windows_NT)
  ENV_CHECK_CMD = powershell -NoProfile -ExecutionPolicy Bypass -File scripts/env-check.ps1
  SETUP_SECRET_CMD = powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup-kestra-secret.ps1
  LAUNCH_CMD = powershell -NoProfile -ExecutionPolicy Bypass -File scripts/launch.ps1
else
  ENV_CHECK_CMD = bash scripts/env-check.sh
  SETUP_SECRET_CMD = bash scripts/setup-kestra-secret.sh
  LAUNCH_CMD = bash scripts/launch.sh
endif

.PHONY: help setup env-check setup-secrets docker-config up down logs launch test clean

help:
	@echo "Smart Energy Analytics — Makefile"
	@echo "  setup / env-check / setup-secrets"
	@echo "  up / down / logs / launch   Conteneurs (+ URLs Kestra & Streamlit)"
	@echo "  docker-config / test / clean"
	@echo "Pipeline ELT : UI Kestra (pas ce Makefile)"
	@echo ""
	@echo "Sans Make :"
	@echo "  Windows : .\\scripts\\launch.ps1  |  setup-kestra-secret.ps1  |  env-check.ps1"
	@echo "  Unix    : bash scripts/launch.sh |  setup-kestra-secret.sh   |  env-check.sh"

setup:
	@test -f .env || cp .env.example .env
	@echo ".env prêt — renseigner GCP_CREDENTIALS_PATH puis make setup-secrets"

env-check:
	@$(ENV_CHECK_CMD)

setup-secrets:
	@$(SETUP_SECRET_CMD)

docker-config:
	docker compose config

up:
	docker compose up -d --build

launch:
	@$(LAUNCH_CMD)

down:
	docker compose down --remove-orphans

logs:
	docker compose logs -f --tail=200

test:
	uv sync --all-extras
	uv run pytest -q

clean:
	rm -rf .pytest_cache dbt/target dbt/logs dbt/dbt_packages 2>/dev/null || true
	@echo "Caches nettoyés."
