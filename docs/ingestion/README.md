# Ingestion

Pipeline Kestra : inspection HF → download shards → validation PyArrow → GCS Bronze → manifeste SUCCESS → load BQ.

Préfixe GCS : `bronze/entsoe/actual_load/`.  
CLI : `uv run python -m sea_ingestion …`
