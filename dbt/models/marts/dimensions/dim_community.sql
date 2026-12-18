{{
  config(
    materialized='table',
    schema='marts',
    tags=['marts', 'dimension']
  )
}}

select
    community_id,
    count(*) as n_hourly_rows,
    min(ts_hour) as first_ts,
    max(ts_hour) as last_ts,
    any_value(usage_role) as usage_role,
    any_value(geography_tag) as geography_tag
from {{ ref('stg_heew_community_energy') }}
group by community_id
