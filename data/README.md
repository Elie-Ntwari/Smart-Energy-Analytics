# data/

Zones de stockage **locales** pour le développement.  
Le Data Lake cloud (Bronze Parquet sur GCS/S3) et le Warehouse (BigQuery) restent les cibles de production du Capstone.

Les fichiers placés ici concernent le terrain expérimental **London SmartMeter (Royaume-Uni)**.  
Ils ne doivent jamais être présentés comme des données SNEL / RDC.

| Sous-dossier | Rôle |
|--------------|------|
| `raw/` | Fichiers sources téléchargés localement (CSV/ZIP, etc.) |
| `bronze/` | Parquet Bronze local / cache |
| `silver/` | Exports ou caches Silver locaux |
| `gold/` | Exports ou caches Gold locaux |

## Règle absolue

**Ne jamais committer** le dataset London Smart Meter ni tout fichier volumineux.  
Seuls `.gitkeep` et README sont versionnés dans ces dossiers.
