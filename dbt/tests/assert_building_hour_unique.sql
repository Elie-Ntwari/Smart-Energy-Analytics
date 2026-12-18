-- Doublons building × heure
select
    building_id,
    ts_hour,
    count(*) as n
from {{ ref('fact_building_energy_hourly') }}
group by 1, 2
having count(*) > 1
