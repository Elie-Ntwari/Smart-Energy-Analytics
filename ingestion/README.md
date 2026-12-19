# ingestion/ — `sea_ingestion` (ENTSO-E Actual Load)

Dépendances : **uv** (`pyproject.toml` + `uv.lock`).

## Commandes

```powershell
uv sync
uv run python -m sea_ingestion inspect
uv run python -m sea_ingestion check-infra
uv run python -m sea_ingestion bronze-pipeline --allow-download
uv run python -m sea_ingestion load-bq
```

Source : Hugging Face `hsilvosa/entsoe-day-ahead` · config **`actual_load`**.  
Bronze GCS : `bronze/entsoe/actual_load/{source,parquet,manifests,reports}/`.
