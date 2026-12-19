{{ config(materialized='table') }}

select distinct
  country_code
from {{ ref('stg_entsoe_actual_load') }}
where country_code is not null
