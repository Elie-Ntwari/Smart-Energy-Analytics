# orchestration/ — Flows Kestra

Namespace : `sea`  
Image : `sea-kestra:local` · runner **Process**  
Workdir : `/tmp/sea-work`

| Flow | Inputs | Rôle |
|------|--------|------|
| `00_infrastructure_setup` | `terraform_action`, `confirm_apply` | Terraform plan/apply + vérif GCP |
| `01_entsoe_inspection` | — | Métadonnées HF + liste shards |
| `02_entsoe_ingestion_bronze` | `allow_download`, `force_reingest` | Download → validate → GCS |
| `03_bronze_to_bigquery_raw` | — | GCS → `sea_raw.entsoe_actual_load` |
| `04_dbt_silver_gold` | — | `dbt build` |
| `05_data_quality` | — | `dbt test` |
| `06_pipeline_full` | `allow_download`, `force_reingest` | Chaîne complète |

## Règles Kestra 1.1

- `defaults` ⇒ `required: true`
- Booléens : type **`BOOL`** (pas `BOOLEAN`)
- Infra déjà créée → flow **00** facultatif
- Flow **03** refuse Bronze vide / manifeste non SUCCESS
