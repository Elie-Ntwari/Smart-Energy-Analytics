{{
  config(
    materialized='view',
    schema='staging',
    tags=['staging', 'heew', 'weather']
  )
}}

{#
  Météo régionale (Total_weather.csv).
  Les variables météo citées dans la publication sont :
  temperature, dew point, humidity, wind speed, wind gust, pressure, precipitation.
  Les EN-TÊTES EXACTS du CSV seront confirmés à l'inspection.
  En attendant, on expose le grain temporel + métadonnées et on conserve
  les colonnes numériques via EXCEPT des colonnes déjà typées.
  Après inspection, enrichir ce modèle avec des alias explicites.
#}

with source as (
    select * from {{ source('sea_raw', 'heew_weather_raw') }}
)

select
    cast(coalesce(entity_id, 'TOTAL') as string) as weather_region_id,
    cast(coalesce(hierarchy_level, 'weather') as string) as hierarchy_level,
    cast(source_file as string) as source_file,
    cast(Year as int64) as year,
    cast(Month as int64) as month,
    cast(Day as int64) as day,
    cast(Hour as int64) as hour,
    {{ heew_timestamp('Year', 'Month', 'Day', 'Hour') }} as ts_hour,
    cast(ingested_at_utc as string) as ingested_at_utc,
    cast('regional_weather' as string) as weather_grain,
    cast('ASU_USA' as string) as geography_tag,
    cast('Do not fabricate building-level weather' as string) as weather_scope_note
from source
