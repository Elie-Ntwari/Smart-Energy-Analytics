# Nettoyage et coûts

## Coûts potentiels

- Stockage GCS Bronze (CSV + Parquet ~ volume HEEW)
- Stockage BigQuery RAW/SILVER/GOLD
- Requêtes BigQuery (dashboard : requêtes filtrées + cache Streamlit)
- Conteneurs locaux : coût machine uniquement

## Nettoyage volontaire

1. Vider le bucket manuellement dans la console GCS **ou**
2. `terraform destroy` **uniquement** après confirmation explicite
3. Pour autoriser la destruction d’un bucket non vide :  
   `force_destroy_bucket = true` dans `terraform.tfvars` (temporaire)

**Aucune cible Makefile n’exécute `terraform destroy`.**

## CI vs CD

| CI (GitHub Actions) | CD |
|---------------------|----|
| pytest, YAML, compose config, dbt parse | Désactivé par défaut |
| Pas d’ingestion HEEW | Pas de terraform apply |
| Pas de credentials GCP | Activer seulement avec secrets dédiés |
