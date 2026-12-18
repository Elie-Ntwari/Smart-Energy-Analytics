# Architecture — Vue d'ensemble (HEEW)

**Projet :** Smart Energy Analytics  
**Groupe 4** · Domaine Énergie · UPC-FASI Master 1 · 2026  
**Statut :** Architecture validée + implémentation livrée dans le dépôt (exécution manuelle par l’équipe).

## Vision métier

Concevoir une plateforme Big Data pour **analyser, prévoir et optimiser** la consommation énergétique des **bâtiments**, avec une valorisation stratégique pour la **RDC**.

Le terrain expérimental est **HEEW** (Arizona State University, États-Unis).  
Ces données ne sont **ni** des mesures congolaises, **ni** des données du réseau SNEL.

## Objectif architectural

Transformer les fichiers HEEW multi-sources en données analytiques fiables, historisées et documentées, puis en indicateurs utiles à la gestion énergétique des bâtiments.

## Couches logiques (guide UPC)

```text
┌─────────────────────────────────────────────────────────────────┐
│  Couche 6 — BI                   Streamlit                      │
├─────────────────────────────────────────────────────────────────┤
│  Couche 5 — Analytics Eng.       dbt (staging / int / marts)    │
├─────────────────────────────────────────────────────────────────┤
│  Couche 4 — Data Warehouse       BigQuery (Silver / Gold)       │
├─────────────────────────────────────────────────────────────────┤
│  Couche 3 — Data Lake            GCS/S3 Bronze (Parquet)        │
├─────────────────────────────────────────────────────────────────┤
│  Couche 2 — Ingestion / Orch.    Kestra + Python/Pandas         │
├─────────────────────────────────────────────────────────────────┤
│  Couche 1 — IaC & Runtime        Terraform + Docker Compose     │
└─────────────────────────────────────────────────────────────────┘
```

Diagramme : [`architecture_globale_heew.png`](architecture_globale_heew.png)  
Word de référence : [`02_Architecture_globale_Groupe4_HEEW.docx`](02_Architecture_globale_Groupe4_HEEW.docx)

## Flux cible (batch)

1. Télécharger l'archive Figshare ; enregistrer DOI, licence, date d'accès, empreintes.
2. Inventorier fichiers, niveaux hiérarchiques, périodes et colonnes.
3. Profiler lignes, doublons, manquants, unités, statut des valeurs.
4. Bronze : préserver sources + manifeste de provenance (Parquet sur GCS/S3).
5. Silver : parser dates, normaliser unités, distinguer observé / imputé / structurellement absent.
6. Gold : faits/dimensions dbt ; agrégats horaires, journaliers, mensuels.
7. Contrôler la cohérence hiérarchique (pas de double comptage).
8. Publier KPIs et visualisations dans Streamlit.

## Hiérarchie HEEW (règle critique)

| Niveau | Traitement |
|--------|------------|
| Bâtiment | Niveau principal d'analyse |
| Communauté | Agrégat de contrôle — ne pas l'ajouter aux bâtiments |
| Région | Agrégat global — ne pas l'ajouter aux deux autres |

## Choix technologiques

| Besoin | Choix | Alternative |
|--------|-------|-------------|
| IaC | Terraform | — |
| Conteneurs | Docker Compose | — |
| Orchestration | Kestra | Apache Airflow |
| Ingestion | Python / Pandas | — |
| Lake | GCS + Parquet | AWS S3 + Parquet |
| Warehouse | BigQuery | — |
| Transformations | dbt-bigquery | — |
| BI | Streamlit | Looker Studio |
| Streaming (option) | Kafka / Redpanda | — |

## Périmètre d’exécution

- Terraform, Compose, flows Kestra, dbt et Streamlit sont **dans le dépôt**.
- Aucun téléchargement massif automatique de HEEW (flag explicite requis).
- Schéma colonnes aligné sur Dong et al. 2025 Table 2 — à confirmer à l’inspection réelle.
- Validation opérationnelle = exécution humaine + confirmation.
