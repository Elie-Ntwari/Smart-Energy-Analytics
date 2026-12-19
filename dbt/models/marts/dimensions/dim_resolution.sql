{{ config(materialized='table') }}

select distinct
  resolution
from {{ ref('stg_entsoe_actual_load') }}
where resolution is not null
