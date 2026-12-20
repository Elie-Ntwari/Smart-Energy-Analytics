select zone_key, timestamp_utc, count(*) as n
from {{ ref('fact_electricity_load') }}
group by zone_key, timestamp_utc
having count(*) > 1
