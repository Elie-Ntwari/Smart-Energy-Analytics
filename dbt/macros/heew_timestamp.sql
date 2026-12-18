{% macro heew_timestamp(year_col='Year', month_col='Month', day_col='Day', hour_col='Hour') -%}
  {#- Construit un TIMESTAMP UTC naïf à partir des colonnes calendaires HEEW. -#}
  TIMESTAMP(
    DATETIME(
      DATE({{ year_col }}, {{ month_col }}, {{ day_col }}),
      TIME({{ hour_col }}, 0, 0)
    )
  )
{%- endmacro %}
