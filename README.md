# Smart Energy Analytics

**Rapport technique d’ingénierie** — Capstone Big Data Analytics · UPC-FASI · Master 1 · Groupe 4 · 2026

Plateforme d’**analyse de la demande électrique européenne** à partir de l’**Actual Load ENTSO-E** publié sur Hugging Face (`hsilvosa/entsoe-day-ahead`, configuration **`actual_load`** uniquement).

| Élément | Valeur |
|---------|--------|
| Source | [Hugging Face — entsoe-day-ahead / actual_load](https://huggingface.co/datasets/hsilvosa/entsoe-day-ahead) |
| Unité analytique | **MW** (puissance) — conserver `unit_source` (souvent `MAW`) |
| Licence dataset | `other` — vérifier les conditions ENTSO-E avant redistribution |
| Hors périmètre | Pas de mesures RDC / SNEL ; pas de day-ahead prices ; pas de somme aveugle de zones |

> Ne pas mélanger les résolutions **PT15M / PT30M / PT60M** dans une même comparaison sans agrégation explicite.  
> Ne pas additionner des zones sans contrôler les périmètres (chevauchements possibles).

---

## Démonstration et livrables

| Livrable | Accès |
|----------|-------|
| Vidéo de démonstration (Terraform, Kestra, dbt, dashboard) | https://youtu.be/35--XUbtVYo |
| Dashboard public | LIEN_DASHBOARD (Streamlit Community Cloud, lecture de `sea_gold`) |
| Dashboard local | `.\scripts\launch.ps1` (Windows) ou `make launch`, puis http://localhost:8501 |
| Orchestrateur | http://localhost:8080 (Kestra, namespace `sea`, flow `06_pipeline_full`) |
| Documentation dbt et lineage | procédure dans [`docs/phase4-analytics.md`](docs/phase4-analytics.md#81-génération-de-la-documentation-dbt-et-visualisation-du-lineage) |

| Pipeline Kestra | Lineage dbt | Dashboard |
|-----------------|-------------|-----------|
| ![Exécution du flow 06 dans Kestra](docs/captures/kestra_pipeline.png) | ![Graphe de lineage dbt](docs/captures/lineage_dbt.png) | ![Dashboard Streamlit](docs/captures/dashboard.png) |

---

## Table des matières

1. [Problématique](#1-problématique)
2. [Objectifs et périmètre](#2-objectifs-et-périmètre)
3. [Architecture](#3-architecture)
4. [Choix technologiques](#4-choix-technologiques)
5. [Structure du dépôt et modules](#5-structure-du-dépôt-et-modules)
6. [Modèle de données](#6-modèle-de-données)
7. [Guide de reproduction](#7-guide-de-reproduction)
8. [Orchestration Kestra](#8-orchestration-kestra)
9. [Sécurité et opérations](#9-sécurité-et-opérations)
10. [Dépannage](#10-dépannage)

---

## 1. Problématique

Les gestionnaires de réseau européens publient des séries temporelles de **charge électrique réelle** (Actual Load) par zone de marché. Ces données sont volumineuses, multi-résolution et multi-zones : les exploiter « à la main » (téléchargements locaux, tableurs, scripts non versionnés) ne tient pas pour un projet Big Data reproductible.

**Question centrale**

> Comment une plateforme Big Data peut-elle ingérer, historiser et transformer les séries de charge électrique de plusieurs zones européennes afin d’analyser les profils de demande, identifier les périodes de pointe, comparer les comportements entre zones et pays, et mettre en évidence les évolutions temporelles — avec traçabilité, idempotence et un dashboard métier ?

**Pourquoi ce sujet compte pour la RDC**

La SNEL et les gestionnaires de bâtiments ou de sites industriels en RDC font face aux mêmes questions que les gestionnaires européens : à quelle heure la demande culmine, quelles zones sont les plus chargées, comment la consommation évolue d'une saison à l'autre. La différence tient aux données : il n'existe pas aujourd'hui de série publique de charge horaire par zone pour le réseau congolais. Le projet utilise donc ENTSO-E comme terrain d'expérimentation, avec des données réelles, volumineuses et ouvertes, pour construire une chaîne complète (ingestion, entrepôt, modèle en étoile, tests, dashboard) qui pourrait être rebranchée sur des relevés SNEL ou sur des compteurs de sites congolais dès qu'ils seront disponibles. Les résultats affichés restent des mesures européennes et ne sont jamais présentés comme congolais.

**Contraintes d’ingénierie retenues**

- Pas de data lake local persistant : workdir **éphémère** dans le conteneur Kestra.
- Ingestion **contrôlée** : un seul choix `ingest_mode` = `sample_5` (test / refill) ou `all`.
- Infrastructure GCP **déclarative** (Terraform) : le flow `00` enchaîne plan puis apply ; pas de `destroy`.
- Orchestration **centrale** dans Kestra ; Make / scripts ne font que démarrer l’environnement local.

---

## 2. Objectifs et périmètre

| Objectif | Livrable |
|----------|----------|
| Ingestion fiable | Parquet Bronze GCS + manifeste SUCCESS + commit HF |
| Warehouse | BigQuery RAW → Silver → Gold (médallion) |
| Qualité | Tests dbt ; validation schéma / unités à l’ingestion |
| Restitution | Dashboard Streamlit (Load Monitoring) sur Gold uniquement |
| Reproductibilité | `uv.lock`, Docker Compose, flows versionnés, `.env.example` |

**Hors scope :** prévision ML, prix day-ahead, données hors config `actual_load`, purge automatique d'anciens objets dans GCS.

---

## 3. Architecture

### 3.1 Vue médallion (données)

```mermaid
flowchart TB
  subgraph Source
    HF["Hugging Face<br/>hsilvosa/entsoe-day-ahead<br/>config: actual_load"]
  end

  subgraph Orchestration["Orchestration — Kestra 1.1"]
    F01[01 inspection]
    F02[02 ingestion Bronze]
    F03[03 load RAW]
    F04[04 dbt Silver/Gold]
    F05[05 dbt test]
    F00[00 Terraform plan+apply]
    F06[06 pipeline full]
    F06 --> F00 --> F01 --> F02 --> F03 --> F04 --> F05
  end

  subgraph Bronze["Lake — GCS"]
    B["gs://sea-bronze-…/bronze/entsoe/actual_load/<br/>source · parquet · manifests · reports"]
  end

  subgraph Warehouse["Warehouse — BigQuery"]
    RAW["sea_raw<br/>entsoe_actual_load"]
    SIL["sea_silver<br/>stg_entsoe_actual_load"]
    GOLD["sea_gold<br/>fact_electricity_load + dims"]
  end

  subgraph BI
    ST[Streamlit Dashboard]
  end

  HF --> F02
  F02 --> B
  B --> F03 --> RAW --> F04 --> SIL --> GOLD --> ST
```

### 3.2 Vue composants (runtime local + cloud)

```mermaid
flowchart LR
  subgraph Local["Poste développeur"]
    DC[Docker Compose]
    PG[(Postgres Kestra)]
    K[Kestra]
    DASH[Streamlit]
    DC --- PG
    DC --- K
    DC --- DASH
  end

  subgraph GCP["Google Cloud"]
    GCS[(Cloud Storage Bronze)]
    BQ[(BigQuery<br/>raw / silver / gold)]
    TF[Terraform IaC]
  end

  HF[(Hugging Face)]

  K -->|download + validate| HF
  K -->|Parquet + manifests| GCS
  K -->|load| BQ
  K -->|dbt build / test| BQ
  DASH -->|lecture Gold| BQ
  TF -.->|bucket + datasets + markers| GCS
  TF -.->|datasets| BQ
```

### 3.3 Préfixes Bronze

```
gs://sea-bronze-<project_number>/bronze/entsoe/actual_load/
├── source/       # artefacts / copies utiles à la provenance
├── parquet/      # shards Parquet normalisés
├── manifests/    # idempotence (SUCCESS / échecs)
└── reports/      # rapports d’inspection / validation
```

### 3.4 Séparation des responsabilités

| Couche | Qui pilote | Qui ne pilote pas |
|--------|------------|-------------------|
| Conteneurs locaux | `make launch` ou `scripts/launch.*` | — |
| ELT (download → BQ → dbt) | **Kestra** (flows `00`–`06`) | Makefile |
| Provisionnement GCP | Terraform (flow `00` ou CLI) | scripts ad hoc `gcloud create` |

---

## 4. Choix technologiques

| Domaine | Choix | Justification |
|---------|-------|---------------|
| **IaC** | Terraform | Bucket Bronze, datasets BQ et markers ; le flow `00` exécute plan puis apply sans input |
| **Runtime local** | Docker Compose | Postgres + Kestra + Streamlit isolés, reproductibles |
| **Orchestration** | Kestra 1.1 | Flows YAML versionnés, secrets, subflows, inputs `BOOL` ; Process runner |
| **Packaging Python** | **uv** (`pyproject.toml` + `uv.lock`) | Résolution rapide, arbre **figé** (`uv sync --frozen` en Docker/CI), une seule source de vérité — préféré à un `requirements.txt` plat |
| **Ingestion** | `huggingface_hub` + PyArrow + pandas | Accès config `actual_load`, validation Parquet, écriture GCS |
| **Lake** | GCS Parquet | Format colonnaire, partition logique par préfixe, compatible BigQuery |
| **Warehouse** | BigQuery | Scalable, SQL analytique, intégration dbt native |
| **Transform** | dbt-core + dbt-bigquery **1.12** | Staging → marts, tests, documentation des modèles |
| **BI** | Streamlit + Plotly | Dashboard Load Monitoring ; **état vide explicite** si Gold absent (pas de données fictives) |
| **Secrets** | `.env` + secret Kestra `GCP_CREDS` | JSON SA hors Git ; Base64 injecté via `setup-kestra-secret` |

**Pourquoi uv plutôt que pip ?**  
`uv lock` fige l’ensemble du graphe de dépendances. Les images Docker font `uv sync --frozen` : même versions en local, dans Kestra et sur le dashboard. Pas de dérive silencieuse entre `pip install` et un fichier requirements incomplet.

---

## 5. Structure du dépôt et modules

```
Smart-Energy-Analytics/
├── ingestion/sea_ingestion/   # CLI + pipeline HF → Bronze → BQ
├── orchestration/flows/       # Flows Kestra 00–06
├── dbt/                       # models staging / marts + tests
├── dashboard/                 # Streamlit
├── terraform/                 # GCS + BigQuery + markers
├── docker/                    # kestra.Dockerfile
├── scripts/                   # launch / env-check / setup-secrets (Win + Unix)
├── docs/                      # architecture, qualité, décisions, captures
├── docker-compose.yml
├── Makefile                   # wrappers OS-aware
├── pyproject.toml · uv.lock
└── .env.example
```

### 5.1 Modules Python (`ingestion/sea_ingestion`)

| Module | Rôle | Packages principaux |
|--------|------|---------------------|
| `cli.py` / `__main__.py` | Point d’entrée `python -m sea_ingestion` | argparse |
| `config.py` | Lit `.env` (projet, bucket, HF, workdir) | `python-dotenv` |
| `huggingface_entsoe.py` | Liste / télécharge `data/actual_load/*.parquet` | `huggingface_hub` |
| `entsoe_validate.py` | Contrôle schéma, unités, charges négatives | `pyarrow` |
| `entsoe_pipeline.py` | Modes `all` / `sample_5`, refill, manifeste | HF + GCS + validate |
| `gcs_upload.py` | Upload / existence / refill des objets Bronze | `google-cloud-storage` |
| `manifest.py` | Manifeste SUCCESS / FAILED | json |
| `bq_load.py` | Parquet GCS → `sea_raw` (staging puis table cible) | `google-cloud-bigquery` |
| `infra_check.py` | Vérifie bucket + datasets | storage + bigquery |
| `hashing.py` / `report.py` | SHA-256 et rapports JSON | hashlib |

### 5.2 Comment ça s’enchaîne

```mermaid
sequenceDiagram
  participant U as Opérateur
  participant K as Kestra
  participant HF as Hugging Face
  participant GCS as GCS Bronze
  participant BQ as BigQuery
  participant D as dbt
  participant S as Streamlit

  U->>K: ingest_mode = sample_5 ou all
  K->>K: 00 terraform plan + apply
  K->>HF: 01 inspect (liste + commit SHA)
  K->>HF: 02 download des shards choisis
  K->>GCS: Parquet + manifeste SUCCESS
  K->>BQ: 03 load sea_raw.entsoe_actual_load
  K->>D: 04 dbt build Silver/Gold
  K->>D: 05 dbt test
  S->>BQ: lecture sea_gold uniquement
```

---

## 6. Modèle de données

### RAW (`sea_raw`)

- Table cible : `entsoe_actual_load` (chargement depuis Bronze Parquet, avec staging si besoin).

### Silver (`sea_silver`)

- `stg_entsoe_actual_load` — typage, nettoyage, normalisation des clés zone / pays / résolution.

### Gold (`sea_gold`)

| Objet | Rôle |
|-------|------|
| `fact_electricity_load` | Fait de charge (MW) — partition mensuelle sur `observation_date`, cluster `zone_key`, `country_code`, `resolution` (voir 6.1) |
| `dim_date` / `dim_time` | Calendrier et horodatage |
| `dim_zone` / `dim_country` | Référentiels géographiques / marché |
| `dim_resolution` | PT15M, PT30M, PT60M |

Le dashboard lit **uniquement** Gold.

### 6.1 Partitionnement et clustering de `fact_electricity_load`

Partition mensuelle sur `observation_date`. L'historique couvre 2015 à 2026, soit plus de 4 300 jours. BigQuery accepte 10 000 partitions par table, mais un même job ne peut en modifier que 4 000. Or `dbt build` recrée la table entière en un seul job : avec un partitionnement journalier, la construction dépasserait cette limite et échouerait. Le découpage mensuel donne environ 140 partitions, bien en dessous des deux limites, tout en gardant des partitions assez fines pour les filtres de période.

Cluster sur `zone_key`, `country_code`, `resolution`, dans cet ordre. Ce sont les trois filtres du dashboard, et la zone est le plus sélectif : un graphique porte toujours sur une seule zone. BigQuery trie les blocs de chaque partition selon ces colonnes et ne lit que ceux qui correspondent au filtre.

Effet sur les requêtes : toutes les requêtes du dashboard (`dashboard/lib/bq.py`) filtrent sur `observation_date`, ce qui élimine les partitions hors période, puis sur `zone_key` ou `country_code`, ce qui limite la lecture aux blocs utiles. Le volume scanné, donc le coût, dépend de la période et de la zone choisies, pas de la taille totale de la table. Les valeurs saisies par l'utilisateur passent en paramètres BigQuery, jamais concaténées dans le SQL.

---

## 7. Guide de reproduction

Les explications d’architecture sont ci-dessus. La reproduction commence par le **clonage**.

```mermaid
flowchart TD
  A[git clone] --> B[cd Smart-Energy-Analytics]
  B --> C[.env + JSON SA]
  C --> D[setup-secrets]
  D --> E[launch Docker]
  E --> F[Importer flows Kestra]
  F --> G["06_pipeline_full<br/>ingest_mode = sample_5 ou all"]
  G --> H[Streamlit :8501]
```

### 7.1 Prérequis

| Outil | Rôle |
|-------|------|
| Git | Cloner le dépôt |
| Docker Desktop (ou Docker Engine + Compose v2) | Conteneurs |
| Compte GCP + clé JSON service account | GCS + BigQuery |
| [uv](https://docs.astral.sh/uv/) | Tests / sync local (optionnel si tout passe par Docker) |
| Make (**optionnel**) | Raccourcis ; sinon `scripts/` ou `docker compose` |

APIs GCP : Cloud Storage, BigQuery. Le SA doit lire/écrire le bucket et les datasets.

### 7.2 Cloner le dépôt

```bash
git clone https://github.com/Elie-Ntwari/Smart-Energy-Analytics.git
cd Smart-Energy-Analytics
```

### 7.3 Make ou sans Make

Make n’est **pas obligatoire**. Chaque cible a un équivalent script / Compose.

| Action | Avec Make | Windows sans Make | Linux / macOS sans Make |
|--------|-----------|-------------------|-------------------------|
| Créer `.env` | `make setup` | `Copy-Item .env.example .env` | `cp .env.example .env` |
| Secrets Kestra | `make setup-secrets` | `.\scripts\setup-kestra-secret.ps1` | `bash scripts/setup-kestra-secret.sh` |
| Contrôle env | `make env-check` | `.\scripts\env-check.ps1` | `bash scripts/env-check.sh` |
| Démarrer + URLs | `make launch` | `.\scripts\launch.ps1` | `bash scripts/launch.sh` |
| Démarrer sans message | `make up` | `docker compose up -d --build` | `docker compose up -d --build` |
| Logs | `make logs` | `docker compose logs -f --tail=200` | `docker compose logs -f --tail=200` |
| Arrêt | `make down` | `docker compose down --remove-orphans` | `docker compose down --remove-orphans` |
| Tests | `make test` | `uv sync --all-extras` puis `uv run pytest -q` | idem |
| Config Compose | `make docker-config` | `docker compose config` | `docker compose config` |

Windows : si vous installez Make, préférer `choco install make -y` (éviter GnuWin32 via winget).

### 7.4 Configurer `.env`

**Windows**

```powershell
Copy-Item .env.example .env
# Éditer .env : GCP_CREDENTIALS_PATH = chemin ABSOLU du JSON SA
.\scripts\setup-kestra-secret.ps1
.\scripts\env-check.ps1
```

**Linux / macOS**

```bash
cp .env.example .env
# Éditer .env : GCP_CREDENTIALS_PATH
bash scripts/setup-kestra-secret.sh
bash scripts/env-check.sh
```

| Variable | Description |
|----------|-------------|
| `GCP_CREDENTIALS_PATH` | Chemin absolu du JSON SA (monté dans Streamlit) |
| `GCP_PROJECT_ID` / `GCP_BUCKET_NAME` | Projet et bucket Bronze |
| `BQ_*_DATASET` | `sea_raw` / `sea_silver` / `sea_gold` |
| `SECRET_GCP_CREDS` | Rempli par `setup-kestra-secret` (Base64) |
| `HF_REPO_ID` / `HF_CONFIG` / `HF_REVISION` | Défauts : `hsilvosa/entsoe-day-ahead` · `actual_load` · `main` |

Ne jamais committer `.env` ni le JSON SA.

### 7.5 Démarrer les conteneurs

```powershell
# Windows sans Make
.\scripts\launch.ps1
```

```bash
# Linux / macOS sans Make
bash scripts/launch.sh
```

```bash
# Avec Make (tous OS)
make launch
```

| Service | URL |
|---------|-----|
| Kestra | http://localhost:8080 |
| Streamlit | http://localhost:8501 |

### 7.6 Importer les flows et lancer le pipeline

1. Kestra → **Flows** → importer tous les YAML de `orchestration/flows/` (namespace **`sea`**). Ré-importer après chaque changement de YAML.
2. Secret Kestra **`GCP_CREDS`** = contenu JSON du service account.
3. Exécuter **`06_pipeline_full`**. Un seul input :
   - **`sample_5`** : 5 fichiers (rapide). S’ils existent déjà dans GCS, ils sont **réécrits** (refill).
   - **`all`** : tous les shards `actual_load` (~335 Mo). Les objets déjà présents sont conservés.
4. Le flow `06` enchaîne tout seul : `00` (plan+apply) → `01` → `02` → `03` → `04` → `05`.
5. Ouvrir Streamlit : Gold alimente le dashboard (sinon état vide explicite).

`00` peut aussi être lancé seul : aucun input, plan puis apply, échec si une étape casse.

Vérifier Bronze :

```bash
gcloud storage ls "gs://sea-bronze-423037641046/bronze/entsoe/actual_load/"
```

### 7.7 Tests unitaires (hôte)

```bash
uv sync --all-extras
uv run pytest -q
```

### 7.8 Arrêt

```bash
docker compose down --remove-orphans
```

---

## 8. Orchestration Kestra

Namespace : **`sea`**. Seul input métier : **`ingest_mode`** (`sample_5` \| `all`) sur les flows `02` et `06`.

| Flow | Input | Commandes / packages | Rôle |
|------|-------|----------------------|------|
| `00_infrastructure_setup` | aucun | `terraform init/validate/plan/apply` puis `python -m sea_ingestion check-infra` | Provisionne bucket + datasets |
| `01_entsoe_inspection` | aucun | `python -m sea_ingestion inspect` · `huggingface_hub` | Liste shards + commit SHA |
| `02_entsoe_ingestion_bronze` | `ingest_mode` | `python -m sea_ingestion bronze-pipeline --mode …` · HF + PyArrow + GCS | Download, validate, Bronze |
| `03_bronze_to_bigquery_raw` | aucun | `python -m sea_ingestion load-bq` · `google-cloud-bigquery` | GCS → `sea_raw.entsoe_actual_load` |
| `04_dbt_silver_gold` | aucun | `dbt deps` · `dbt debug` · `dbt build` (dbt 1.12) | Silver / Gold |
| `05_data_quality` | aucun | `dbt deps` · `dbt test` | Tests qualité |
| `06_pipeline_full` | `ingest_mode` | sous-flows `00`→`05` | Chaîne complète |

```mermaid
flowchart LR
  IN["ingest_mode<br/>sample_5 | all"] --> F06[06 pipeline full]
  F06 --> F00[00 plan + apply]
  F00 --> F01[01 inspect HF]
  F01 --> F02[02 Bronze]
  F02 --> F03[03 RAW BQ]
  F03 --> F04[04 dbt build]
  F04 --> F05[05 dbt test]
```

Le Makefile **ne lance pas** ces flows : toute l’ELT passe par l’UI Kestra.

---

## 9. Sécurité et opérations

| Règle | Détail |
|-------|--------|
| Secrets | `.env` local + secret Kestra `GCP_CREDS` ; flows : `{{ secret('GCP_CREDS') }}` |
| Apply Terraform | Automatique dans `00` / `06` ; jamais de destroy |
| Ingestion | Un seul choix `ingest_mode` ; `sample_5` refill les 5 shards |
| Dashboard | Credentials montés en lecture seule (`:ro`) |
| Données fictives | Interdites dans Streamlit si Gold vide |

---

### 9.1 Déploiement public du dashboard (Streamlit Community Cloud)

1. share.streamlit.io → New app → dépôt `Elie-Ntwari/Smart-Energy-Analytics`, branche `main`, fichier `dashboard/app.py`.
2. Advanced settings → Python 3.12 ; Secrets : coller le contenu de `dashboard/.streamlit/secrets.toml.example` rempli avec la clé du compte de service (lecture BigQuery suffit).
3. Les dépendances viennent de `dashboard/requirements.txt`. Chaque push sur `main` redéploie l'application (CD).

La clé n'est jamais dans Git : `**/.streamlit/secrets.toml` est ignoré, et `lib/bq.py` lit `st.secrets` seulement si la variable d'environnement locale est absente.

### 9.2 Intégration continue

`.github/workflows/ci.yml` s'exécute à chaque push et pull request : ruff, pytest (validation ENTSO-E, couche BigQuery du dashboard, structure des 7 DAGs Kestra, projet dbt : références, absence de cycle, partition et cluster, tests déclarés), validation de `docker-compose.yml` et `dbt parse`.

## 10. Dépannage

| Symptôme | Piste |
|----------|--------|
| `make` introuvable | `.\scripts\launch.ps1` ou `bash scripts/launch.sh` |
| Flow `00` / `06` en échec Terraform | Lire les logs plan/apply ; vérifier `GCP_CREDS` et droits SA |
| Flow 02 / 06 sans Bronze | Relancer `06` avec `ingest_mode=sample_5` ou `all` |
| Flow 03 : Parquet introuvable | Vérifier `gcloud storage ls …/parquet/` ; ré-exécuter 02 |
| Streamlit vide | Gold non peuplé → terminer 04 |
| Anciens inputs `allow_download` | Ré-importer les YAML : le seul input est `ingest_mode` |
| Image Kestra obsolète | `scripts/launch.*` ou `docker compose up -d --build` |

---

## Documentation complémentaire

| Document | Contenu |
|----------|---------|
| `orchestration/README.md` | Détail des flows |
| `terraform/README.md` | Ressources GCP |
| `docs/` | Notes d’architecture / qualité |
| `docs/phase4-analytics.md` | Analytics engineering, qualité, procédure lineage |
| `docs/archive/heew/` | Livrables du premier cadrage (dataset HEEW) |

---

*Smart Energy Analytics — Groupe 4 · UPC-FASI · 2026*
