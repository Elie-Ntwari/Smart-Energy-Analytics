# Architecture médallion (Bronze / Silver / Gold)

**Statut :** cadrage Phase 1 — conventions de dépôt uniquement.  
**Contexte métier :** KPIs de demande électrique / pointes / profils (orientation SNEL–RDC ; données expérimentales London SmartMeter).

## Principes

Le projet adopte une architecture **médallion** alignée sur le Data Lake (Bronze) et le Data Warehouse BigQuery (Silver / Gold via dbt).

| Couche | Emplacement cible | Contenu attendu | Outil principal |
|--------|-------------------|-----------------|-----------------|
| **Bronze** | GCS/S3 (Parquet) + miroir local `data/bronze/` | Données brutes ou quasi-brutes, schéma proche de la source UK, historisées | Ingestion + orchestration |
| **Silver** | BigQuery (+ cache local optionnel `data/silver/`) | Données nettoyées, typées, dédupliquées, prêtes à l’analyse de demande | dbt `staging` / `intermediate` |
| **Gold** | BigQuery (+ cache local optionnel `data/gold/`) | Marts métiers : faits et dimensions pour KPIs de pointe, profils, tarifs | dbt `marts` |

## Mapping avec dbt

```text
Bronze (Lake Parquet — London SmartMeter)
        │  sources dbt
        ▼
dbt/models/staging/        →  Silver léger (stg_*)
        │
        ▼
dbt/models/intermediate/   →  Silver enrichi (int_*)
        │
        ▼
dbt/models/marts/          →  Gold (fact_*, dim_*) — aide à la décision
```

## Zones locales `data/`

Les dossiers `data/raw|bronze|silver|gold` servent au **développement local** et aux caches.  
Ils sont **exclus du versioning Git** (voir `.gitignore`). Seuls `.gitkeep` et README de dossier sont conservés.

## Qualité & gouvernance (prévues, non implémentées)

- Tests dbt : `unique`, `not_null`, `relationships`, tests custom dans `dbt/tests/`.
- Partitionnement temporel et clustering sur les tables Gold BigQuery.
- Indicateur de **taux de complétude** des séries temporelles (KPI qualité).
- Documentation du lineage dbt (à capturer dans `docs/` en fin de projet).

## Avertissement schéma & géographie

- Aucune colonne physique n’est définie ici : inspection réelle du dataset requise.
- Les marts Gold décrivent des phénomènes observés sur des données **londoniennes**.
- L’adaptation à la RDC / SNEL est une **perspective de transfert méthodologique**, pas une affirmation de couverture réseau congolaise.
