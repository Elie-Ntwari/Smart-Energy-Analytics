-- Aucune ligne du fait bâtiment ne doit porter un niveau community/region.
select *
from {{ ref('fact_building_energy_hourly') }}
where building_id like 'CN%'
   or building_id = 'TOTAL'
