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

### 8.1. Génération de la documentation dbt et visualisation du lineage

Cette procédure permet d'accéder à la documentation générée par
dbt Core et de visualiser les dépendances entre les modèles.

#### Prérequis

- Docker Desktop démarré.
- Projet Smart-Energy-Analytics disponible localement.
- Variables d'environnement GCP configurées.
- Identifiants BigQuery configurés.

#### Étape 1 : Démarrer les services Docker

Depuis la racine du projet, exécuter dans PowerShell :

```powershell
docker compose up -d postgres kestra
```

#### Étape 2 : Générer la documentation dbt

Exécuter la commande suivante :

```powershell
@'
import os
import base64
import tempfile
import subprocess
from pathlib import Path

with tempfile.TemporaryDirectory() as directory:
    credentials = Path(directory) / "credentials.json"
    credentials.write_bytes(
        base64.b64decode(os.environ["SECRET_GCP_CREDS"])
    )

    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = str(credentials)

    subprocess.run(
        ["dbt", "docs", "generate", "--profiles-dir", "."],
        cwd="/app/project/dbt",
        env=env,
        check=True
    )
'@ | docker compose exec -T kestra python -
```

Cette commande génère la documentation dans le dossier
`dbt/target`, notamment les fichiers :

- `index.html` : interface de documentation.
- `manifest.json` : modèles, tests et dépendances.
- `catalog.json` : métadonnées des tables et des vues.

#### Étape 3 : Démarrer le serveur HTTP local

```powershell
python -m http.server 8000 --bind 127.0.0.1 --directory dbt/target
```

Laisser ce terminal actif pendant la consultation
de la documentation.

#### Étape 4 : Accéder à la documentation

Ouvrir un deuxième terminal PowerShell et exécuter :

```powershell
Start-Process "http://127.0.0.1:8000/#!/overview"
```

La documentation est accessible depuis le navigateur
de la machine locale à l'adresse :

http://127.0.0.1:8000/

#### Étape 5 : Visualiser le graphe de lineage

Dans l'interface dbt, cliquer sur le bouton
« View Lineage Graph » situé en bas à droite.

Le graphe représente les différentes étapes de transformation :

- Source RAW : `sea_raw.entsoe_actual_load`.
- Staging : `stg_entsoe_actual_load`.
- Intermediate : `int_electricity_load_validated`.
- Table de faits : `fact_electricity_load`.
- Dimensions : `dim_country`, `dim_zone`, `dim_date`,
  `dim_time` et `dim_resolution`.

Le lineage permet de comprendre l'origine des données,
de visualiser les dépendances entre les modèles et
d'identifier les conséquences d'une modification
sur les transformations suivantes.

#### Étape 6 : Arrêter les services

Arrêter le serveur HTTP avec `Ctrl + C`, puis exécuter :

```powershell
docker compose down
```

La documentation étant générée localement dans le dossier
`dbt/target`, chaque collaborateur doit exécuter cette
procédure sur sa propre machine.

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
