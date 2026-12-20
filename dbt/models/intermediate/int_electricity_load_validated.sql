{{
  config(
    materialized='view',
    schema='intermediate',
    description='Validation des mesures de charge électrique'
  )
}}

select *
from {{ ref('stg_entsoe_actual_load') }}
where load_mw is not null
  and load_mw >= 0