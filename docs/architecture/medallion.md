# Architecture médallion (Bronze / Silver / Gold)

Source : ENTSO-E Actual Load, publié sur Hugging Face (`hsilvosa/entsoe-day-ahead`, configuration `actual_load`). Unité analytique : MW (puissance).

## Couches

| Couche | Emplacement | Contenu | Produit par |
|--------|-------------|---------|-------------|
| Bronze | `gs://sea-bronze-<project_number>/bronze/entsoe/actual_load/` | Shards Parquet validés, manifestes SUCCESS / FAILED, rapports | Flow Kestra `02` (`sea_ingestion bronze-pipeline`) |
| RAW | BigQuery `sea_raw.entsoe_actual_load` | Copie tabulaire du Bronze, sans transformation métier | Flow `03` (`sea_ingestion load-bq`) |
| Silver | BigQuery `sea_silver` | `stg_entsoe_actual_load` (typage, horodatage UTC, unité source conservée), `int_electricity_load_validated` | Flow `04` (dbt staging / intermediate) |
| Gold | BigQuery `sea_gold` | `fact_electricity_load` + `dim_date`, `dim_time`, `dim_zone`, `dim_country`, `dim_resolution` | Flow `04` (dbt marts) |

## Lineage dbt

```text
sea_raw.entsoe_actual_load
    → stg_entsoe_actual_load            (Silver, vue)
        → int_electricity_load_validated (Silver)
            → fact_electricity_load      (Gold, partition mois + cluster)
        → dim_zone / dim_country / dim_date / dim_time / dim_resolution (Gold)
```

## Contrôles qualité

- À l'ingestion (`entsoe_validate.py`, pytest) : schéma attendu, unité (`MAW` / `MW`), charges négatives (erreur), charges manquantes (avertissement, sans imputation).
- Dans dbt : `unique` et `not_null` sur les clés, `relationships` du fait vers les dimensions, `accepted_values` sur la résolution, tests SQL (grain unique, charge non négative, table non vide, unité valide, cohérence avec `dim_time`).

## Règles d'interprétation

- Ne pas additionner des zones sans vérifier leurs périmètres : certaines zones se chevauchent.
- Ne pas mélanger PT15M, PT30M et PT60M dans une même comparaison sans agrégation explicite.
- MW est une puissance : ne pas présenter les valeurs comme des MWh.
- Les données sont européennes. La transposition à la RDC est une perspective méthodologique, pas une mesure congolaise.
