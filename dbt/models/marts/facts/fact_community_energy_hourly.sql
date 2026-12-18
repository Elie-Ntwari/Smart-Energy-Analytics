{{
  config(
    materialized='table',
    schema='marts',
    tags=['marts', 'fact', 'community'],
    partition_by={
      "field": "ts_hour",
      "data_type": "timestamp",
      "granularity": "month"
    },
    cluster_by=['community_id']
  )
}}

{# Agrégat de contrôle — ne pas additionner aux faits bâtiment. #}

select
    concat(community_id, '|', cast(ts_hour as string)) as community_hour_key,
    community_id,
    ts_hour,
    year,
    month,
    day,
    hour,
    weekday,
    electricity_kw,
    pv_kw,
    cooling_ton,
    heat_mmbtu,
    total_energy_mmbtu,
    emission_ton_est,
    value_status,
    usage_role,
    geography_tag,
    source_file,
    ingested_at_utc
from {{ ref('stg_heew_community_energy') }}
