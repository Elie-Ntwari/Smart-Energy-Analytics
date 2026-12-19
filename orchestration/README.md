# orchestration/ — Flows Kestra

Namespace : `sea`  
Image : `sea-kestra:local` · runner **Process**  
Workdir : `/tmp/sea-work`

| Flow | Inputs | Rôle |
|------|--------|------|
| `00_infrastructure_setup` | — | Terraform init → validate → **plan** → **apply** → vérif GCP |
| `01_entsoe_inspection` | — | Métadonnées HF + liste shards |
| `02_entsoe_ingestion_bronze` | **`ingest_mode`** (`sample_5` \| `all`) | Download → validate → GCS |
| `03_bronze_to_bigquery_raw` | — | GCS → `sea_raw.entsoe_actual_load` |
| `04_dbt_silver_gold` | — | `dbt deps` + `debug` + `build` |
| `05_data_quality` | — | `dbt deps` + `test` |
| `06_pipeline_full` | **`ingest_mode`** (`sample_5` \| `all`) | Chaîne 00 → 05 |

## Règles Kestra 1.1

- `defaults` ⇒ `required: true`
- Un seul choix à renseigner sur `02` / `06` : `ingest_mode`
- `sample_5` : 5 premiers Parquet, réécrits s’ils existent déjà (refill)
- `all` : tous les shards ; skip si l’objet GCS existe déjà
- Flow **00** n’a aucun input ; jamais de `terraform destroy`
- Flow **03** refuse Bronze vide / manifeste non SUCCESS
- Après modification des YAML : **ré-importer** les flows dans l’UI Kestra
