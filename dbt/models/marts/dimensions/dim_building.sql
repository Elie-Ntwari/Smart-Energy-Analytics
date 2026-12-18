{{
  config(
    materialized='table',
    schema='marts',
    tags=['marts', 'dimension']
  )
}}

select
    building_id,
    count(*) as n_hourly_rows,
    min(ts_hour) as first_ts,
    max(ts_hour) as last_ts,
    countif(pv_kw is not null and pv_kw > 0) as hours_with_pv_positive,
    countif(cooling_ton is not null) as hours_with_cooling,
    countif(heat_mmbtu is not null) as hours_with_heat,
    any_value(geography_tag) as geography_tag
from {{ ref('stg_heew_building_energy') }}
group by building_id
