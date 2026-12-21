# Responsabilités des dossiers

| Dossier | Responsabilité |
|---------|----------------|
| `.github/workflows/` | CI GitHub Actions (pas de CD cloud) |
| `config/` | Configuration générale non secrète |
| `ingestion/sea_ingestion/` | Package Python d'ingestion ENTSO-E (Hugging Face → GCS → BigQuery) |
| `dbt/models/staging/` | Modèles `stg_*` (Silver) |
| `dbt/models/intermediate/` | Modèles `int_*` |
| `dbt/models/marts/` | `fact_*` / `dim_*` (Gold) |
| `dbt/tests/` | Tests dbt SQL métier |
| `orchestration/flows/` | Flows Kestra `00`–`06` |
| `streaming/` | Option streaming (non activée) |
| `terraform/` | IaC bucket Bronze + datasets BQ |
| `dashboard/` | Streamlit (lecture Gold) |
| `scripts/` | Lancement, secrets Kestra, env-check (PowerShell et Bash) |
| `tests/` | pytest synthétique |
| `docs/` | Cadrage, architecture, qualité, décisions, captures, archive |

## Fichiers racine

`.env.example`, `.gitignore`, `docker-compose.yml`, `Makefile`, `pyproject.toml`, `uv.lock`, `README.md`, `Dockerfile`
