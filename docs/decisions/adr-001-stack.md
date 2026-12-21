# ADR-001 — Choix de stack

**Statut :** accepté (cadrage Groupe 4)  
**Date :** 2026

## Contexte

Capstone UPC 2026 exige une Modern Data Stack batch reproductible.

## Décision

| Couche | Choix | Motif |
|--------|-------|-------|
| IaC | Terraform + provider Google ~> 5.40 | Reproductibilité GCP |
| Runtime | Docker Compose | Démo locale Windows |
| Orchestration | Kestra v1.1.0 | UI claire pour démo orale |
| Ingestion | Python/Pandas + Parquet | Chunking, contrôle scientifique |
| Lake | GCS Bronze unique | Coût / simplicité |
| Warehouse | BigQuery sea_raw / sea_silver / sea_gold | Médallion claire |
| Transform | dbt-bigquery | Tests + lineage |
| BI | Streamlit | 2+ viz métiers, scénarios |

## Non-choix

- Kafka / Spark : hors nécessité (batch historique)
- Trois buckets médallion : Silver/Gold vivent dans BigQuery
- Retéléchargement systématique de la source à chaque run : évité (manifeste SUCCESS, `ingest_mode`)
