# =============================================================================
# Smart Energy Analytics — Makefile
# Capstone Big Data Analytics | UPC-FASI | Master 1 | Groupe 4 | 2026
#
# Phase 1: command catalogue only. Targets that depend on later phases will
# print a clear message until the corresponding code is implemented.
# Prefer Git Bash / WSL / Linux for `make` on Windows hosts.
# =============================================================================

.PHONY: help setup env-check up down config tree clean \
	tf-init tf-plan tf-apply ingest dbt-deps dbt-run dbt-test dashboard

help:
	@echo "Smart Energy Analytics — available targets"
	@echo "  make setup       Copy .env.example -> .env (if missing)"
	@echo "  make env-check   Verify .env exists"
	@echo "  make tree        Show project directory tree"
	@echo "  make config      Validate docker-compose.yml"
	@echo "  make up          Start Docker services (Phase 2+)"
	@echo "  make down        Stop Docker services"
	@echo "  make tf-init     Terraform init (Phase 2)"
	@echo "  make tf-plan     Terraform plan (Phase 2)"
	@echo "  make tf-apply    Terraform apply (Phase 2)"
	@echo "  make ingest      Run ingestion pipeline (Phase 3)"
	@echo "  make dbt-deps    Install dbt packages (Phase 4)"
	@echo "  make dbt-run     Run dbt models (Phase 4)"
	@echo "  make dbt-test    Run dbt tests (Phase 4)"
	@echo "  make dashboard   Launch Streamlit (Phase 5)"
	@echo "  make clean       Remove local caches / temp artefacts"

setup:
	@test -f .env || (cp .env.example .env && echo "Created .env from .env.example")
	@test -f .env && echo ".env ready"

env-check:
	@test -f .env && echo ".env found" || (echo "Missing .env — run: make setup" && exit 1)

tree:
	@echo "Project structure:"
	@find . -type d \
		! -path './.git*' \
		! -path './.venv*' \
		! -path '*/__pycache__*' \
		| sort

config:
	docker compose config

up:
	@echo "[Phase 2+] Docker services not enabled yet. Uncomment services in docker-compose.yml first."

down:
	docker compose --profile init down --remove-orphans

tf-init:
	@echo "[Phase 2] Terraform manifests not implemented yet. See terraform/README.md"

tf-plan:
	@echo "[Phase 2] Terraform manifests not implemented yet. See terraform/README.md"

tf-apply:
	@echo "[Phase 2] Terraform manifests not implemented yet. See terraform/README.md"

ingest:
	@echo "[Phase 3] Ingestion pipeline not implemented yet. See ingestion/README.md"

dbt-deps:
	@echo "[Phase 4] dbt project not initialized yet. See dbt/README.md"

dbt-run:
	@echo "[Phase 4] dbt project not initialized yet. See dbt/README.md"

dbt-test:
	@echo "[Phase 4] dbt project not initialized yet. See dbt/README.md"

dashboard:
	@echo "[Phase 5] Streamlit dashboard not implemented yet. See dashboard/README.md"

clean:
	rm -rf .pytest_cache dbt/target dbt/logs 2>/dev/null || true
	@echo "Cleaned local caches where present."
