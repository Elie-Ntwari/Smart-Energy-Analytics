{{
  config(
    materialized='table',
    schema='marts',
    tags=['marts', 'dimension']
  )
}}

select distinct
    ts_hour,
    year,
    month,
    day,
    hour,
    weekday,
    extract(dayofweek from ts_hour) as bq_day_of_week,
    format_timestamp('%Y-%m-%d', ts_hour) as date_str
from {{ ref('stg_heew_building_energy') }}
