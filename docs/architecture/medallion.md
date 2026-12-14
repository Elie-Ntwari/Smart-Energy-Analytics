# Architecture médallion (Bronze / Silver / Gold) — HEEW

**Statut :** cadrage Phase 1.  
**Contexte :** gestion énergétique des bâtiments ; terrain expérimental HEEW (ASU / USA) ; valorisation RDC.

## Principes

| Couche | Emplacement cible | Contenu attendu | Outil |
|--------|-------------------|-----------------|-------|
| **Bronze** | GCS/S3 (Parquet) + `data/bronze/` | Sources HEEW préservées, provenance, lots, partitions | Ingestion + orchestration |
| **Silver** | BigQuery (+ cache `data/silver/`) | Typage, unités, statut observé/imputé/absent structurel | dbt staging / intermediate |
| **Gold** | BigQuery (+ cache `data/gold/`) | Faits & dimensions : énergie bâtiment, météo, communautés | dbt marts |

## Mapping dbt

```text
Bronze (HEEW Parquet)
        │
        ▼
dbt/models/staging/        →  stg_*
        │
        ▼
dbt/models/intermediate/   →  int_*
        │
        ▼
dbt/models/marts/          →  fact_* / dim_*
```

## Contrôles qualité prévus

- Provenance (fichier, version, date d'ingestion)
- Statut des valeurs (observé / imputé / absence structurelle)
- Disponibilité des équipements (pas de PV ≠ panne)
- Unicité clé bâtiment-heure (selon schéma réel)
- Unités (ne pas additionner kW, Ton, mmBtu sans conversion)
- Hiérarchie (pas de double comptage)
- Tests dbt + pytest

## Avertissements

- Aucune colonne physique inventée avant inspection des fichiers.
- Les marts Gold décrivent des phénomènes observés sur des données **américaines (ASU)**.
- L'adaptation RDC est une **perspective méthodologique**, pas une couverture terrain congolaise.
