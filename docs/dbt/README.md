# Documentation dbt

Voir aussi [`dbt/README.md`](../../dbt/README.md).

## Lineage cible

```text
sea_raw.heew_*_raw
    → stg_heew_*
        → int_building_energy_enriched
            → fact_building_energy_hourly
            → dim_building / dim_time
        → fact_community_energy_hourly
        → fact_weather_hourly
```

## Docs HTML

```powershell
cd dbt
dbt docs generate
dbt docs serve
```

Le dashboard Streamlit ne lit que les modèles **marts** (dataset `sea_gold`).
