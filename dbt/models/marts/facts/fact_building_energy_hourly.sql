{{
  config(
    materialized='table',
    schema='marts',
    tags=['marts', 'fact', 'building'],
    partition_by={
      "field": "ts_hour",
      "data_type": "timestamp",
      "granularity": "month"
    },
    cluster_by=['building_id']
  )
}}

{#
  Fait principal — grain bâtiment × heure.
  Partition : ts_hour (mois). Clustering : building_id.
  Dashboard Streamlit : lire UNIQUEMENT cette couche Gold (+ dims).
#}

select
    building_hour_key,
    building_id,
    ts_hour,
    year,
    month,
    day,
    hour,
    weekday,
    electricity_kw,
    electricity_kwh_est,
    pv_kw,
    pv_to_load_ratio,
    cooling_ton,
    heat_mmbtu,
    total_energy_mmbtu,
    emission_ton_est,
    value_status,
    geography_tag,
    source_file,
    ingested_at_utc
from {{ ref('int_building_energy_enriched') }}
