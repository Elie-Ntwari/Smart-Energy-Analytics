{{
  config(
    materialized='view',
    description='Staging ENTSO-E Actual Load — normalisation légère, pas d''imputation'
  )
}}

with src as (
  select *
  from {{ source('sea_raw', 'entsoe_actual_load') }}
)

select
  cast(record_id as string) as record_id,
  timestamp(timestamp_utc) as timestamp_utc,
  date(timestamp(timestamp_utc)) as observation_date,
  extract(hour from timestamp(timestamp_utc)) as hour_of_day,
  extract(dayofweek from timestamp(timestamp_utc)) as day_of_week,
  cast(zone_key as string) as zone_key,
  cast(zone_name as string) as zone_name,
  cast(country_code as string) as country_code,
  cast(eic_code as string) as eic_code,
  cast(load as float64) as load_mw_source,
  -- Unité source conservée ; MAW (ENTSO-E) = MW. Pas de conversion aveugle.
  cast(unit as string) as unit_source,
  case
    when upper(cast(unit as string)) in ('MAW', 'MW') then cast(load as float64)
    else cast(load as float64)
  end as load_mw,
  cast(resolution as string) as resolution,
  cast(curve_type as string) as curve_type,
  cast(business_type as string) as business_type,
  cast(document_id as string) as document_id,
  cast(revision_number as int64) as revision_number,
  cast(timeseries_id as string) as timeseries_id,
  cast(source_file as string) as source_file
from src
where record_id is not null
  and timestamp_utc is not null
  and zone_key is not null
