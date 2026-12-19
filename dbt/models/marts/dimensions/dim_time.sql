{{ config(materialized='table') }}

select distinct
  hour_of_day,
  day_of_week
from {{ ref('stg_entsoe_actual_load') }}
