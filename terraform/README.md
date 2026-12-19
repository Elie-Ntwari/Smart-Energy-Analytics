# Terraform — SEA

Ressources : bucket Bronze `sea-bronze-<project_number>`, datasets `sea_raw` / `sea_silver` / `sea_gold`.

Markers : `bronze/entsoe/actual_load/{source,parquet,manifests,reports}/.keep`.

Exécution recommandée : flow Kestra `00_infrastructure_setup` (plan puis apply confirmé).  
**Pas de destroy automatique.**
