# dbt/

Projet **Analytics Engineering** (dbt-bigquery) pour transformer les données  
Silver → Gold selon une modélisation dimensionnelle (star schema).

## Structure

```text
dbt/
├── models/
│   ├── staging/        # stg_* — nettoyage / typage
│   ├── intermediate/   # int_* — règles intermédiaires
│   └── marts/          # fact_* / dim_* — marts métiers
├── macros/
└── tests/              # tests SQL personnalisés
```

## Phase 1

- Arborescence créée.
- **Pas** de `dbt_project.yml` complet ni de modèles SQL métier.
- **Aucune colonne inventée** : les modèles arriveront après inspection du dataset (Jours 8–10).
