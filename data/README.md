# data/

Zones de stockage **locales** pour le développement.  
Cibles de production : Data Lake GCS/S3 (Bronze Parquet) et BigQuery (Silver/Gold).

Les fichiers placés ici concernent le terrain expérimental **HEEW** (Arizona State University, États-Unis).  
Ils ne doivent jamais être présentés comme des données de bâtiments congolais ou SNEL.

| Sous-dossier | Rôle |
|--------------|------|
| `raw/` | Archive Figshare / CSV HEEW téléchargés localement |
| `bronze/` | Parquet Bronze local / cache |
| `silver/` | Exports ou caches Silver locaux |
| `gold/` | Exports ou caches Gold locaux |

## Règle absolue

**Ne jamais committer** le dataset HEEW complet ni tout fichier volumineux.  
Seuls `.gitkeep` et README sont versionnés dans ces dossiers.
