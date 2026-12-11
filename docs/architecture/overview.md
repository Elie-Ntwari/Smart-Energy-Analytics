# Architecture — Vue d’ensemble

**Projet :** Smart Energy Analytics  
**Groupe 4** · Domaine Énergie · UPC-FASI Master 1 · 2026  
**Statut :** Document de cadrage (Phase 1) — non opérationnel.

## Vision métier

Concevoir une plateforme Big Data d’**aide à la décision** pour une **gestion intelligente de la demande électrique**, avec une orientation stratégique vers les défis énergétiques de la **RDC** (référence métier : **SNEL**).

Le terrain expérimental de données est le jeu **London SmartMeter** (UK Power Networks / London Datastore).  
Ces données sont **britanniques** : elles ne constituent ni un jumeau du réseau SNEL, ni des mesures de consommation congolaise.

## Objectif technique

Mettre en place une plateforme Modern Data Stack permettant d’ingérer, stocker, transformer et restituer des données de consommation électrique résidentielle à une granularité temporelle de **30 minutes**, afin de produire des KPIs de demande, de pointe et de profils utiles à la planification.

## Couches logiques (guide d’examen)

```text
┌─────────────────────────────────────────────────────────────────┐
│  Couche 6 — Restitution          Streamlit                      │
├─────────────────────────────────────────────────────────────────┤
│  Couche 5 — Analytics Eng.       dbt (staging / int / marts)    │
├─────────────────────────────────────────────────────────────────┤
│  Couche 4 — Data Warehouse       BigQuery (Silver / Gold)       │
├─────────────────────────────────────────────────────────────────┤
│  Couche 3 — Data Lake            GCS/S3 Bronze (Parquet)        │
├─────────────────────────────────────────────────────────────────┤
│  Couche 2 — Ingestion / Orch.    Kestra + Python/Pandas (± stream)│
├─────────────────────────────────────────────────────────────────┤
│  Couche 1 — IaC & Runtime        Terraform + Docker Compose     │
└─────────────────────────────────────────────────────────────────┘
```

Diagramme visuel : [`architecture_globale.png`](architecture_globale.png)  
Document Word de référence : [`02_architecture_globale_smart_energy.docx`](02_architecture_globale_smart_energy.docx)

## Flux cible (batch principal)

1. **Extraction** depuis London Datastore (fichiers hors Git).
2. **Orchestration** idempotente via Kestra (retries, planification).
3. **Persistance Bronze** en Parquet sur object storage cloud (GCS préféré).
4. **Chargement** vers BigQuery (zone staging / Silver).
5. **Transformation dbt** : staging → intermediate → marts (star schema).
6. **Optimisation DWH** : partitionnement temporel **et** clustering justifiés.
7. **Restitution** Streamlit : visualisations temporelles et catégorielles (demande, pointes, profils).

## Option streaming (ultérieure)

Le dossier `streaming/` est réservé à une simulation éventuelle (Redpanda/Kafka).  
Non activée en Phase 1.

## Choix technologiques retenus (cadrage)

| Besoin | Choix | Alternative documentée |
|--------|-------|------------------------|
| IaC | Terraform | — |
| Conteneurs | Docker Compose | — |
| Orchestration | Kestra | Apache Airflow |
| Ingestion initiale | Python / Pandas | — |
| Lake | GCS + Parquet | AWS S3 + Parquet |
| Warehouse | BigQuery | Snowflake (hors scope actuel) |
| Transformations | dbt-bigquery | — |
| BI | Streamlit | Looker Studio / Metabase |
| Streaming (option) | Kafka / Redpanda | — |

## Périmètre métier / hors périmètre

**Dans le périmètre :** aide à la planification, anticipation des pointes, profils de consommation, KPIs de demande, simulation conceptuelle de déplacement de charge (phases ultérieures).

**Hors périmètre :** décision automatique de coupure / allotement de ménages ; invention de données SNEL ; présentation des résultats UK comme résultats RDC.

## Non-objectifs de la Phase 1

- Pas de manifests Terraform exécutables.
- Pas de DAGs / flows opérationnels.
- Pas de modèles dbt compilables.
- Pas de schéma de colonnes inventé.
- Pas de jeux de données artificiels présentés comme réels.

## Prochaine mise à jour documentaire

Après inspection réelle du dataset : ajouter `data-contract.md` (entités, granularité, clés candidates) **uniquement** à partir des fichiers observés.
