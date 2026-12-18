{{
  config(
    materialized='view',
    schema='intermediate',
    tags=['intermediate', 'heew', 'building']
  )
}}

{#
  Enrichissement bâtiment : clés métier, indicateurs dérivés simples.
  Conversion indicative kW×1h → kWh (si Electricity est bien une puissance moyenne horaire).
  À confirmer après inspection des unités réelles.
#}

with b as (
    select * from {{ ref('stg_heew_building_energy') }}
)

select
    building_id,
    ts_hour,
    year,
    month,
    day,
    hour,
    weekday,
    electricity_kw,
    pv_kw,
    cooling_ton,
    heat_mmbtu,
    total_energy_mmbtu,
    emission_ton_est,
    -- Énergie électrique horaire estimée (kWh) si Electricity = kW moyen sur l'heure
    electricity_kw * 1.0 as electricity_kwh_est,
    case
        when electricity_kw is null or electricity_kw = 0 then null
        when pv_kw is null then null
        else pv_kw / nullif(electricity_kw, 0)
    end as pv_to_load_ratio,
    value_status,
    geography_tag,
    source_file,
    ingested_at_utc,
    -- Clé de dédoublonnage
    concat(building_id, '|', cast(ts_hour as string)) as building_hour_key
from b
