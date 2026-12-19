{{
  config(
    materialized='table',
    partition_by={'field': 'observation_date', 'data_type': 'date', 'granularity': 'month'},
    cluster_by=['zone_key', 'country_code', 'resolution'],
    description='Fait charge électrique — grain zone × timestamp (résolution source). Partition mois (historique > 4000 jours), cluster zone/pays/résolution.'
  )
}}

select
  record_id,
  timestamp_utc,
  observation_date,
  hour_of_day,
  day_of_week,
  zone_key,
  country_code,
  eic_code,
  load_mw,
  unit_source,
  resolution,
  document_id,
  revision_number,
  source_file
from {{ ref('stg_entsoe_actual_load') }}
where load_mw is not null
  and load_mw >= 0
