# Responsabilités des dossiers

Phase 1 — Cadrage HEEW · UPC-FASI · Master 1 · Groupe 4 · 2026.

| Dossier | Responsabilité | Versionné ? |
|---------|----------------|-------------|
| `config/` | Paramètres non secrets | Oui |
| `data/raw/` | Extractions locales HEEW (hors Git) | Structure oui |
| `data/bronze\|silver\|gold/` | Caches locaux médallion | Structure oui |
| `ingestion/` | Extraction / chargement Bronze | Oui (code) |
| `orchestration/` | Flows Kestra / DAGs Airflow | Oui |
| `streaming/` | Option Kafka/Redpanda | Oui |
| `terraform/` | IaC GCS/S3 + BigQuery | Oui |
| `dbt/` | Staging / intermediate / marts / tests | Oui |
| `dashboard/` | Streamlit | Oui |
| `docs/cadrage/` | Fiche de cadrage HEEW | Oui |
| `docs/architecture/` | Architecture HEEW + diagramme | Oui |
| `docs/archive/london-smartmeter/` | Ancien cadrage London (historique) | Oui |
| `tests/` | pytest | Oui |

## Fichiers racine

`README.md`, `.gitignore`, `.env.example`, `docker-compose.yml`, `Makefile`, `requirements.txt`.
