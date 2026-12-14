# Responsabilités des dossiers

Aligné sur l'arborescence standardisée du guide UPC 2026.

| Dossier | Responsabilité |
|---------|----------------|
| `.github/workflows/` | CI/CD GitHub Actions (optionnel) |
| `config/` | Configuration générale non secrète |
| `dbt/models/staging/` | Modèles `stg_*` |
| `dbt/models/marts/` | Modèles `fact_*` / `dim_*` |
| `dbt/tests/` | Tests dbt personnalisés |
| `orchestration/` | DAGs Kestra / Airflow |
| `streaming/` | Simulation streaming (option) |
| `terraform/` | IaC (`main.tf`, `variables.tf`, `outputs.tf`) |
| `dashboard/` | Streamlit |
| `docs/cadrage/` | Fiche de cadrage HEEW |
| `docs/architecture/` | Architecture HEEW + diagramme |

## Fichiers racine

`.env.example`, `.gitignore`, `docker-compose.yml`, `Makefile`, `README.md`
