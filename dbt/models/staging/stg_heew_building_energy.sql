{{
  config(
    materialized='view',
    schema='staging',
    tags=['staging', 'heew', 'building']
  )
}}

{#
  Staging bâtiment — grain : building × heure.
  Colonnes d'énergie : Dong et al. 2025 Table 2.
  Total_Energy = normalisé depuis "Total Energy" à la conversion Parquet.
#}

with source as (
    select * from {{ source('sea_raw', 'heew_building_energy_raw') }}
),

renamed as (
    select
        cast(entity_id as string) as building_id,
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
        -- HEEW publié = version nettoyée (imputations possibles dans la source).
        cast('cleaned_source' as string) as value_status,
        cast('ASU_USA' as string) as geography_tag
    from source
    where coalesce(hierarchy_level, 'building') = 'building'
)

select * from renamed
