{{
  config(
    materialized='view',
    schema='staging',
    tags=['staging', 'heew', 'region']
  )
}}

{# Agrégat régional — NE PAS additionner aux bâtiments / communautés. #}

with source as (
    select * from {{ source('sea_raw', 'heew_region_energy_raw') }}
),

renamed as (
    select
        cast(coalesce(entity_id, 'TOTAL') as string) as region_id,
        cast(hierarchy_level as string) as hierarchy_level,
        cast(source_file as string) as source_file,
        cast(Year as int64) as year,
        cast(Month as int64) as month,
        cast(Day as int64) as day,
        cast(Hour as int64) as hour,
        cast(Weekday as int64) as weekday,
        {{ heew_timestamp('Year', 'Month', 'Day', 'Hour') }} as ts_hour,
        cast(Electricity as float64) as electricity_kw,
        cast(PV as float64) as pv_kw,
        cast(Cooling as float64) as cooling_ton,
        cast(Heat as float64) as heat_mmbtu,
        cast(Total_Energy as float64) as total_energy_mmbtu,
        cast(Emission as float64) as emission_ton_est,
        cast(ingested_at_utc as string) as ingested_at_utc,
        cast('cleaned_source' as string) as value_status,
        cast('ASU_USA' as string) as geography_tag,
        cast('control_aggregate' as string) as usage_role
    from source
)

select * from renamed
