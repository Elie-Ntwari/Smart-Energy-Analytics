{{
  config(
    materialized='table',
    schema='marts',
    tags=['marts', 'fact', 'weather'],
    partition_by={
      "field": "ts_hour",
      "data_type": "timestamp",
      "granularity": "month"
    }
  )
}}

{#
  Météo au grain régional horaire.
  Ne pas joindre en prétendant une météo mesurée par bâtiment
  si la source n'est que régionale.
#}

select
    concat(weather_region_id, '|', cast(ts_hour as string)) as weather_hour_key,
    weather_region_id,
    ts_hour,
    year,
    month,
    day,
    hour,
    weather_grain,
    weather_scope_note,
    geography_tag,
    source_file,
    ingested_at_utc
from {{ ref('stg_heew_weather') }}
