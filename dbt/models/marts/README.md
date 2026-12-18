# marts/ (Gold — `sea_gold`)

| Modèle | Grain |
|--------|-------|
| `fact_building_energy_hourly` | bâtiment × heure (partition `ts_hour`, cluster `building_id`) |
| `fact_community_energy_hourly` | communauté × heure (contrôle) |
| `fact_weather_hourly` | région × heure |
| `dim_building` / `dim_community` / `dim_time` | dimensions |

Streamlit lit **uniquement** ces tables.
