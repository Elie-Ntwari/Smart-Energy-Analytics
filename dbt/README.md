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
- `fact_electricity_load` : partition mensuelle (`observation_date`) — l’historique ENTSO-E dépasse 4 000 jours
- Ne pas additionner les zones sans contrôler les périmètres ; ne pas mélanger PT15M / PT30M / PT60M
