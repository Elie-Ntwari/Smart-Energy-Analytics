# orchestration/ — Flows Kestra

Namespace : `sea`

| Flow | Rôle |
|------|------|
| `01_heew_inspection` | Métadonnées Figshare + inventaire local |
| `02_heew_ingestion_bronze` | Validation → Parquet → GCS |
| `03_bronze_to_bigquery_raw` | GCS → BigQuery `sea_raw` |
| `04_dbt_silver_gold` | `dbt build` |
| `05_data_quality` | `dbt test` + validation échantillon |
| `06_pipeline_full` | Enchaînement manuel complet |

## Import dans Kestra (démo)

1. Démarrer la stack : `docker compose up -d postgres kestra`
2. Ouvrir http://localhost:8080
3. Créer le namespace `sea` si besoin
4. Importer chaque YAML de `orchestration/flows/` (Flows → Create → From file / Editor)
5. Vérifier que `SECRET_GCP_CREDS` est chargé (`.\scripts\setup-kestra-secret.ps1` puis restart Kestra)
6. Exécuter **manuellement** `06_pipeline_full`

Les secrets ne sont **jamais** écrits dans les YAML.

## Compatibilité

- Image : `kestra/kestra:v1.1.0`
- Secret OS : `SECRET_GCP_CREDS` → `{{ secret('GCP_CREDS') }}`
- Task runners Docker pour Python / dbt
