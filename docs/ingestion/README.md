# Ingestion HEEW

## Commandes

```powershell
uv sync
uv run python -m sea_ingestion meta                 # Figshare metadata
uv run python -m sea_ingestion inventaire           # CSV locaux
# Téléchargement VOLONTAIRE :
$env:HEEW_ALLOW_DOWNLOAD="true"
uv run python -m sea_ingestion download --allow-download
# Inspection partielle :
uv run python -m sea_ingestion download --allow-download --filter BN001
uv run python -m sea_ingestion validate
uv run python -m sea_ingestion convert
uv run python -m sea_ingestion upload-gcs
uv run python -m sea_ingestion load-bq
```

## Bronze GCS

```text
gs://<bucket>/bronze/heew/source/
gs://<bucket>/bronze/heew/parquet/{building,community,region,weather}/
gs://<bucket>/bronze/heew/metadata/
gs://<bucket>/bronze/heew/reports/
```

## Idempotence

- Download : skip si fichier local non vide
- Convert : skip si parquet plus récent que CSV
- Upload : skip si même taille distante
- BQ RAW : `WRITE_TRUNCATE` par table de niveau
