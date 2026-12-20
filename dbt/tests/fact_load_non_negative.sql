select *
from {{ ref('fact_electricity_load') }}
where load_mw < 0
