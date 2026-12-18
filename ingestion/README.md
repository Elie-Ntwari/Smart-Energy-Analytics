# ingestion/ — Module Python HEEW

Package : `sea_ingestion`

## Commandes (à exécuter par l’humain)

```powershell
# Depuis la racine du dépôt
uv sync
uv run python -m sea_ingestion meta
uv run python -m sea_ingestion inventaire
uv run python -m sea_ingestion download --allow-download   # volontaire
uv run python -m sea_ingestion validate
uv run python -m sea_ingestion convert
uv run python -m sea_ingestion upload-gcs
uv run python -m sea_ingestion load-bq
```

## Règles

- Pas de téléchargement automatique du dataset complet (`HEEW_ALLOW_DOWNLOAD=false` par défaut).
- CSV sources préservés ; Parquet en Bronze.
- Hiérarchie : ne pas additionner building + community + region.
- Géographie : ASU / USA — pas RDC / SNEL.
