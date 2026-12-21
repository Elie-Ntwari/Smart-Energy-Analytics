# Qualité des données

## Contrôles à l'ingestion (Python, pytest)

Module `ingestion/sea_ingestion/entsoe_validate.py`, testé par `tests/test_entsoe_validate.py` :

- schéma Parquet attendu pour la configuration `actual_load` ;
- unité source reconnue (`MAW` ou `MW`) ;
- charges négatives signalées ;
- valeurs de charge manquantes comptées et rapportées (pas d'imputation) ;
- manifeste SUCCESS écrit seulement si la validation passe, ce qui rend les relances idempotentes.

## Contrôles dbt (flow Kestra `05_data_quality`)

Tests génériques (`dbt/models/marts/schema.yml`) :

- `unique` et `not_null` sur `record_id` (staging et fait) et sur les clés des dimensions ;
- `relationships` de `fact_electricity_load` vers `dim_zone`, `dim_country` et `dim_date` ;
- `accepted_values` sur `resolution` (PT15M, PT30M, PT60M).

Tests SQL (`dbt/tests/`) :

| Test | Vérifie |
|------|---------|
| `fact_grain_unique` | Une seule ligne par zone × horodatage (grain du fait) |
| `fact_load_non_negative` | Aucune charge négative dans le fait |
| `fact_not_empty` | Le fait Gold contient des lignes |
| `fact_time_relationship` | Chaque couple heure × jour du fait existe dans `dim_time` |
| `dim_time_unique_key` | Clé heure × jour unique et non nulle dans `dim_time` |
| `valid_electricity_unit` | Unité source compatible MW |

## Règles métier

1. Ne pas additionner des zones sans contrôle des périmètres.
2. Ne pas comparer des résolutions différentes sans agrégation explicite.
3. Le dashboard n'affiche jamais de données fictives : si Gold est vide, il affiche un état vide.
