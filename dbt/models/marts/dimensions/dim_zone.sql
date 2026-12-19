{{ config(materialized='table') }}

select distinct
  zone_key,
  zone_name,
  eic_code,
  country_code
from {{ ref('stg_entsoe_actual_load') }}
where zone_key is not null
