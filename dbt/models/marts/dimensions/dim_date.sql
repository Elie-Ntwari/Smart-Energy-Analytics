{{ config(materialized='table') }}

select distinct
  observation_date as date_day,
  extract(year from observation_date) as year,
  extract(month from observation_date) as month,
  extract(day from observation_date) as day,
  extract(dayofweek from observation_date) as day_of_week,
  format_date('%Y-%m', observation_date) as year_month
from {{ ref('stg_entsoe_actual_load') }}
where observation_date is not null
