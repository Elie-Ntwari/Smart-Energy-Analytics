# =============================================================================
# Smart Energy Analytics — Makefile
# Capstone UPC-FASI | Groupe 4 | 2026
#
# Sur Windows : utiliser Git Bash / WSL, ou les scripts PowerShell équivalents
# dans scripts/ (documentés dans le README). Aucune cible n'est auto-exécutée.
#
# NE PAS ajouter terraform destroy ici.
# =============================================================================

.PHONY: help env-check setup setup-secrets infra-init infra-fmt infra-validate \
	infra-plan infra-apply docker-config up down logs kestra-logs \
	ingest-inspect ingest-download ingest-local dbt-debug dbt-compile dbt-build \
	dbt-test test dashboard pipeline-status clean

help:
	@echo "Smart Energy Analytics — cibles Makefile"
	@echo "  help              Cette aide"
	@echo "  setup             Copie .env.example -> .env si absent"
	@echo "  env-check         Vérifie les variables .env (PowerShell)"
	@echo "  setup-secrets     Encode SECRET_GCP_CREDS (PowerShell)"
	@echo "  infra-init|fmt|validate|plan|apply   Terraform"
	@echo "  docker-config     Valide docker-compose.yml"
	@echo "  up / down / logs  Stack Docker (Kestra+Postgres)"
	@echo "  ingest-*          Commandes ingestion HEEW"
	@echo "  dbt-*             Commandes dbt"
	@echo "  test              pytest"
	@echo "  dashboard         Démarre Streamlit (profil dashboard)"
	@echo "  clean             Caches locaux"
	@echo ""
	@echo "DESTRUCTIF : aucun destroy dans ce Makefile. Voir docs/operations/cleanup.md"

setup:
	@test -f .env || cp .env.example .env
	@mkdir -p data/raw/heew data/bronze/parquet data/reports
	@echo ".env et dossiers data/ prêts"

env-check:
	@powershell -NoProfile -ExecutionPolicy Bypass -File scripts/env-check.ps1

setup-secrets:
	@powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup-kestra-secret.ps1

infra-init:
	cd terraform && terraform init

infra-fmt:
	cd terraform && terraform fmt -recursive

infra-validate:
	cd terraform && terraform validate

infra-plan:
	cd terraform && terraform plan

infra-apply:
	@echo "ATTENTION : va créer des ressources GCP. Ctrl+C pour annuler."
	cd terraform && terraform apply

docker-config:
	docker compose config

up:
	docker compose up -d postgres kestra

down:
	docker compose --profile tools --profile dashboard down --remove-orphans

logs:
	docker compose logs -f --tail=200

kestra-logs:
	docker compose logs -f kestra --tail=200

ingest-inspect:
	uv run --directory . python -m sea_ingestion inventaire

ingest-download:
	@echo "Téléchargement VOLONTAIRE du dataset HEEW (volumineux)."
	HEEW_ALLOW_DOWNLOAD=true uv run python -m sea_ingestion download --allow-download

ingest-local:
	uv run python -m sea_ingestion validate
	uv run python -m sea_ingestion convert

dbt-debug:
	cd dbt && dbt debug

dbt-compile:
	cd dbt && dbt compile

dbt-build:
	cd dbt && dbt build

dbt-test:
	cd dbt && dbt test

test:
	PYTHONPATH=ingestion uv run pytest -q

dashboard:
	docker compose --profile dashboard up -d --build

pipeline-status:
	@echo "Vérifier l'UI Kestra : http://localhost:8080 (namespace sea)"
	@echo "Rapports locaux : data/reports/"

clean:
	rm -rf .pytest_cache dbt/target dbt/logs dbt/dbt_packages 2>/dev/null || true
	@echo "Caches nettoyés."
