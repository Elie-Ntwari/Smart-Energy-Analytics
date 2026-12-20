select count(*) as row_count
from {{ ref('fact_electricity_load') }}
having count(*) = 0
