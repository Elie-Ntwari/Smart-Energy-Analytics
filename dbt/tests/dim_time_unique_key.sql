select hour_of_day, day_of_week, count(*) as n
from {{ ref('dim_time') }}
group by hour_of_day, day_of_week
having count(*) > 1
    or hour_of_day is null
    or day_of_week is null
