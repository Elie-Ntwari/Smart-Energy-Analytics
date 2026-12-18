# dbt/ — Analytics Engineering (BigQuery)

## Structure

```text
models/
  staging/       stg_*        (vues Silver)
  intermediate/  int_*
  marts/
    dimensions/  dim_*
    facts/       fact_*       (tables Gold, partitionnées)
```

## Commandes (humain)

```powershell
cd dbt
# profiles.yml utilise GCP_PROJECT_ID, GOOGLE_APPLICATION_CREDENTIALS, BQ_*
dbt deps
dbt debug
dbt compile
dbt build
dbt test
dbt docs generate
dbt docs serve
```

Via Docker :

```powershell
docker compose --profile tools run --rm dbt dbt debug
docker compose --profile tools run --rm dbt dbt build
```

## Règles

- `source()` → RAW ; `ref()` → modèles dbt
- Dashboard = **Gold uniquement**
- Hiérarchie : ne pas additionner building + community + region
- Géographie : ASU / USA
