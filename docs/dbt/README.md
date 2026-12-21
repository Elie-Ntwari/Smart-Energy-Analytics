# Documentation dbt

Voir aussi [`dbt/README.md`](../../dbt/README.md) et la procédure complète de génération du lineage dans [`../phase4-analytics.md`](../phase4-analytics.md) (section 8.1).

## Lineage

```text
sea_raw.entsoe_actual_load
    → stg_entsoe_actual_load
        → int_electricity_load_validated
            → fact_electricity_load
        → dim_zone / dim_country / dim_date / dim_time / dim_resolution
```

Capture du graphe : [`../captures/lineage_dbt.png`](../captures/lineage_dbt.png).

## Docs HTML

Dans le conteneur Kestra (voir `phase4-analytics.md` pour la commande complète avec les credentials) :

```powershell
dbt docs generate --profiles-dir .
python -m http.server 8000 --bind 127.0.0.1 --directory dbt/target
```

Le dashboard Streamlit ne lit que les modèles marts (dataset `sea_gold`).
