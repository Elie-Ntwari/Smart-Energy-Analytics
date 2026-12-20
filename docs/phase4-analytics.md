
# Phase 4 : Analytics Engineering et Data Quality

## 1. Objectif

Transformer les données brutes ENTSO-E en données structurées,
validées et adaptées à l'analyse décisionnelle avec dbt et BigQuery.

## 2. Architecture

- RAW : données brutes ENTSO-E.
- Staging : typage et normalisation.
- Intermediate : filtrage des charges nulles et négatives.
- Marts : table de faits et cinq tables de dimensions.

Le projet comprend huit modèles dbt, dont six tables et deux vues.

## 3. Modélisation dimensionnelle

Table de faits : fact_electricity_load.

Granularité vérifiée : une observation par zone électrique
et par timestamp UTC.

Dimensions :

- dim_country : 34 pays.
- dim_zone : 48 zones électriques.
- dim_date : 4 230 dates.
- dim_time : 168 combinaisons jour et heure.
- dim_resolution : 3 résolutions temporelles.

## 4. Dictionnaire des principales colonnes

- record_id : identifiant unique de l'enregistrement.
- timestamp_utc : date et heure de la mesure en UTC.
- observation_date : date de l'observation.
- zone_key : identifiant de la zone électrique.
- country_code : code du pays.
- load_mw : puissance électrique exprimée en MW.
- unit_source : unité électrique d'origine.
- resolution : intervalle temporel entre les mesures.
- hour_of_day : heure de la journée.
- day_of_week : jour de la semaine.

## 5. Qualité des données

Tests génériques :

- not_null
- unique
- relationships
- accepted_values

Tests personnalisés :

- fact_grain_unique
- valid_electricity_unit
- fact_load_non_negative
- dim_time_unique_key
- fact_time_relationship
- fact_not_empty

Évolution :

- Projet initial : 22 tests.
- Après ajout des tests génériques : 30 tests.
- Après ajout des tests personnalisés : 36 tests.

Résultat final : 36 tests réussis, 0 erreur,
0 avertissement et 0 test ignoré.

## 6. Audit des données

- Nombre d'enregistrements : 7 690 918.
- Doublons zone et timestamp : 0.
- Doublons zone, timestamp et résolution : 0.
- Charges négatives : 0.
- Charges nulles : 0.
- Unité source observée : MAW, correspondant au MW.

## 7. Optimisation du Data Warehouse

Partitionnement mensuel sur observation_date.

Clustering sur :

- zone_key
- country_code
- resolution

### Évaluation du partitionnement

Comparaison en mode dry run :

- Historique complet : 58,68 Mio.
- Janvier 2024 : 0,87 Mio.
- Réduction estimée du volume traité : 98,51 %.

### Évaluation du clustering

Zone testée : AL.

Comparaison avec cache désactivé :

- Sans WHERE : 38,10 Mio.
- Avec WHERE sur zone_key : 21,11 Mio.
- Nombre identique d'observations : 46 201.
- Réduction du volume traité : 44,59 %.

Cette comparaison porte sur deux formes de requêtes
exécutées sur la même table clusterisée. Elle ne constitue
pas une comparaison avec une table non clusterisée.

## 8. Traçabilité

Documentation et graphe de lineage générés avec dbt docs generate.

Orchestration Kestra :

- 04_dbt_silver_gold : construction des modèles.
- 05_data_quality : exécution automatique des tests.

## 9. Contributions de la phase 4

- Ajout du modèle intermédiaire.
- Ajout de huit tests génériques.
- Ajout de six tests personnalisés SQL.
- Vérification de la granularité métier.
- Validation des unités électriques.
- Contrôle de l'intégrité référentielle.
- Évaluation du partitionnement et du clustering.
- Génération du graphe de lineage.
- Documentation technique des résultats.

## 10. Limites

Les réductions de volume traité ne correspondent pas
directement à des réductions du temps d'exécution.

Les mesures en MW représentent une puissance électrique
et non une consommation d'énergie en MWh.

Date de validation : 19 décembre 2026.
