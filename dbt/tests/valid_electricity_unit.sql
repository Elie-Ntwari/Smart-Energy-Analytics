select *
from {{ ref('stg_entsoe_actual_load') }}
where unit_source is null
   or upper(unit_source) not in ('MW', 'MAW')
