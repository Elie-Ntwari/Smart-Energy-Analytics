select f.record_id
from {{ ref('fact_electricity_load') }} as f
where not exists (
    select 1
    from {{ ref('dim_time') }} as d
    where f.hour_of_day = d.hour_of_day
      and f.day_of_week = d.day_of_week
)
