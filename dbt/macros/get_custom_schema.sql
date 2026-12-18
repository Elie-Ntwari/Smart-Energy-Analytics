{% macro generate_schema_name(custom_schema_name, node) -%}
  {#-
    Map dbt schemas vers datasets BigQuery :
      staging / intermediate → BQ_SILVER_DATASET (défaut sea_silver)
      marts → BQ_GOLD_DATASET (défaut sea_gold)
  -#}
  {%- set default_schema = target.schema -%}
  {%- if custom_schema_name is none -%}
    {{ default_schema }}
  {%- else -%}
    {%- if custom_schema_name in ['marts', 'dimensions', 'facts'] -%}
      {{ env_var('BQ_GOLD_DATASET', 'sea_gold') }}
    {%- elif custom_schema_name in ['staging', 'intermediate'] -%}
      {{ env_var('BQ_SILVER_DATASET', 'sea_silver') }}
    {%- else -%}
      {{ custom_schema_name | trim }}
    {%- endif -%}
  {%- endif -%}
{%- endmacro %}
