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

## Table des matières

1. [Problématique](#1-problématique)
2. [Objectifs et périmètre](#2-objectifs-et-périmètre)
3. [Architecture](#3-architecture)
4. [Choix technologiques](#4-choix-technologiques)
5. [Structure du dépôt](#5-structure-du-dépôt)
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

**Contraintes d’ingénierie retenues**

- Pas de data lake local persistant : workdir **éphémère** dans le conteneur Kestra.
- Ingestion **contrôlée** (`allow_download`) — pas de téléchargement massif silencieux.
- Infrastructure GCP **déclarative** (Terraform) ; pas de `destroy` automatique.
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

**Hors scope :** prévision ML, prix day-ahead, données hors config `actual_load`, purge automatique des anciens objets HEEW éventuels dans GCS.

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
    F06[06 pipeline full]
    F06 --> F01 --> F02 --> F03 --> F04 --> F05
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
| **IaC** | Terraform | Bucket Bronze, datasets BQ et markers de préfixes déclaratifs ; apply explicite (`confirm_apply`) |
| **Runtime local** | Docker Compose | Postgres + Kestra + Streamlit isolés, reproductibles |
| **Orchestration** | Kestra 1.1 | Flows YAML versionnés, secrets, subflows, inputs `BOOL` ; Process runner |
| **Packaging Python** | **uv** (`pyproject.toml` + `uv.lock`) | Résolution rapide, arbre **figé** (`uv sync --frozen` en Docker/CI), une seule source de vérité — préféré à un `requirements.txt` plat |
| **Ingestion** | `huggingface_hub` + PyArrow + pandas | Accès config `actual_load`, validation Parquet, écriture GCS |
| **Lake** | GCS Parquet | Format colonnaire, partition logique par préfixe, compatible BigQuery |
| **Warehouse** | BigQuery | Scalable, SQL analytique, intégration dbt native |
| **Transform** | dbt-bigquery | Staging → marts, tests, documentation des modèles |
| **BI** | Streamlit + Plotly | Dashboard Load Monitoring ; **état vide explicite** si Gold absent (pas de données fictives) |
| **Secrets** | `.env` + secret Kestra `GCP_CREDS` | JSON SA hors Git ; Base64 injecté via `setup-kestra-secret` |

**Pourquoi uv plutôt que pip ?**  
`uv lock` fige l’ensemble du graphe de dépendances. Les images Docker font `uv sync --frozen` : même versions en local, dans Kestra et sur le dashboard. Pas de dérive silencieuse entre `pip install` et un fichier requirements incomplet.

---

## 5. Structure du dépôt

```
Smart_Energy_Analytics/
├── ingestion/sea_ingestion/   # CLI + pipeline HF → Bronze → BQ
├── orchestration/flows/       # Flows Kestra 00–06
├── dbt/                       # models staging / marts + tests
├── dashboard/                 # Streamlit
├── terraform/                 # GCS + BigQuery + markers
├── docker/                    # kestra.Dockerfile
├── scripts/                   # launch / env-check / setup-secrets (Win + Unix)
├── docs/                      # notes techniques / migration
├── docker-compose.yml
├── Makefile                   # wrappers OS-aware
├── pyproject.toml · uv.lock
└── .env.example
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
| `fact_electricity_load` | Fait de charge (MW) — partition `observation_date`, cluster `zone_key`, `country_code`, `resolution` |
| `dim_date` / `dim_time` | Calendrier et horodatage |
| `dim_zone` / `dim_country` | Référentiels géographiques / marché |
| `dim_resolution` | PT15M, PT30M, PT60M |

Le dashboard lit **uniquement** Gold.

---

## 7. Guide de reproduction

### 7.1 Prérequis

| Outil | Rôle |
|-------|------|
| Docker Desktop (ou Docker Engine + Compose v2) | Conteneurs |
| Compte GCP + clé JSON service account | GCS + BigQuery |
| [uv](https://docs.astral.sh/uv/) | Tests / sync local (optionnel si tout passe par Docker) |
| Make (**optionnel**) | Raccourcis ; sinon utiliser `scripts/` |

APIs GCP attendues : Cloud Storage, BigQuery. Le SA doit pouvoir lire/écrire le bucket et les datasets du projet.

### 7.2 Démarrage selon l’OS

Le Makefile délègue déjà aux bons scripts (`launch.ps1` / `launch.sh`). Si **Make n’est pas installé** (cas fréquent sous Windows), lancez directement le script.

#### Windows (PowerShell)

```powershell
# Option A — Make disponible (Chocolatey recommandé ; éviter winget GnuWin32.Make)
choco install make -y
Copy-Item .env.example .env
# Éditer .env : GCP_CREDENTIALS_PATH = chemin ABSOLU du JSON SA
make setup-secrets
make env-check
make launch
```

```powershell
# Option B — sans Make (équivalent)
Copy-Item .env.example .env
# Éditer .env : GCP_CREDENTIALS_PATH
.\scripts\setup-kestra-secret.ps1
.\scripts\env-check.ps1
.\scripts\launch.ps1
```

#### Linux / macOS (bash)

```bash
# Option A — Make
cp .env.example .env
# Éditer .env : GCP_CREDENTIALS_PATH
make setup-secrets
make env-check
make launch
```

```bash
# Option B — sans Make
cp .env.example .env
# Éditer .env : GCP_CREDENTIALS_PATH
bash scripts/setup-kestra-secret.sh
bash scripts/env-check.sh
bash scripts/launch.sh
```

### 7.3 Variables `.env` critiques

| Variable | Description |
|----------|-------------|
| `GCP_CREDENTIALS_PATH` | Chemin absolu du JSON SA (monté dans Streamlit) |
| `GCP_PROJECT_ID` / `GCP_BUCKET_NAME` | Projet et bucket Bronze |
| `BQ_*_DATASET` | `sea_raw` / `sea_silver` / `sea_gold` |
| `SECRET_GCP_CREDS` | Rempli par `setup-kestra-secret` (Base64) |
| `HF_REPO_ID` / `HF_CONFIG` / `HF_REVISION` | Défauts : `hsilvosa/entsoe-day-ahead` · `actual_load` · `main` |

Ne jamais committer `.env` ni le JSON SA.

### 7.4 URLs après démarrage

| Service | URL |
|---------|-----|
| Kestra | http://localhost:8080 |
| Streamlit | http://localhost:8501 |

### 7.5 Infrastructure GCP

Si le bucket `sea-bronze-<project_number>` et les datasets existent déjà (cas Groupe 4 après apply initial) : **ne pas relancer** un apply destructif. Le flow `00` reste disponible pour un `plan` / `apply` contrôlé (`terraform_action` + `confirm_apply=true`).

Markers attendus :

```text
gs://sea-bronze-423037641046/bronze/entsoe/actual_load/{source,parquet,manifests,reports}/
```

Vérification :

```bash
# Linux / macOS / Git Bash
gsutil ls "gs://sea-bronze-423037641046/bronze/entsoe/actual_load/"

# Ou
gcloud storage ls "gs://sea-bronze-423037641046/bronze/entsoe/actual_load/"
```

### 7.6 Pipeline données (première fois)

1. Ouvrir Kestra → importer les YAML de `orchestration/flows/` (namespace **`sea`**).
2. Configurer le secret **`GCP_CREDS`** (contenu JSON SA — le script `setup-kestra-secret` prépare aussi `SECRET_GCP_CREDS` pour Compose).
3. **Skip `00`** si l’infra existe déjà.
4. Exécuter **`06_pipeline_full`** avec :
   - `allow_download` = **true** (1ʳᵉ ingestion ; volume de l’ordre de **~335 Mo** pour `actual_load`)
   - `force_reingest` = false (sauf reprise forcée)
5. Attendre la fin des steps 01 → 05.
6. Ouvrir Streamlit : le dashboard se remplit depuis Gold (sinon message d’état vide).

Reprises suivantes : `allow_download=false` si Bronze est déjà peuplé et les manifests SUCCESS sont valides.

### 7.7 Tests unitaires (hôte)

```bash
uv sync --all-extras
uv run pytest -q
# ou : make test
```

### 7.8 Arrêt

```bash
make down
# ou : docker compose down --remove-orphans
```

---

## 8. Orchestration Kestra

Namespace : **`sea`**. Inputs booléens : type Kestra **`BOOL`** (pas `BOOLEAN`, déprécié en 1.1).

| Flow | Rôle |
|------|------|
| `00_infrastructure_setup` | `terraform init/validate/plan` ; `apply` seulement si `terraform_action=apply` **et** `confirm_apply=true`. Pas de destroy. |
| `01_entsoe_inspection` | Liste des shards HF + commit SHA → rapport |
| `02_entsoe_ingestion_bronze` | Download (si autorisé) → validation → upload GCS + manifeste |
| `03_bronze_to_bigquery_raw` | Bronze Parquet → `sea_raw.entsoe_actual_load` |
| `04_dbt_silver_gold` | `dbt build` |
| `05_data_quality` | `dbt test` |
| `06_pipeline_full` | check-infra → 01 → 02 → 03 → 04 → 05 |

Le Makefile **ne lance pas** ces flows : toute l’ELT passe par l’UI (ou l’API) Kestra.

---

## 9. Sécurité et opérations

| Règle | Détail |
|-------|--------|
| Secrets | `.env` local + secret Kestra `GCP_CREDS` ; flows : `{{ secret('GCP_CREDS') }}` |
| Apply Terraform | Explicite et confirmé ; jamais de destroy dans les flows |
| Download HF | Gate `allow_download` (défaut `false`) |
| Dashboard | Credentials montés en lecture seule (`:ro`) |
| Données fictives | Interdites dans Streamlit si Gold vide |

**Cibles Make utiles**

| Cible | Effet |
|-------|--------|
| `make launch` | Build + up + affichage URLs |
| `make up` / `down` / `logs` | Ops Compose |
| `make setup-secrets` | Génère `SECRET_GCP_CREDS` |
| `make env-check` | Contrôle variables / chemins |
| `make test` | pytest via uv |

Équivalents sans Make : `scripts/launch.{ps1,sh}`, `setup-kestra-secret.{ps1,sh}`, `env-check.{ps1,sh}`.

---

## 10. Dépannage

| Symptôme | Piste |
|----------|--------|
| `make` introuvable (Windows) | Utiliser `.\scripts\launch.ps1` ; ou `choco install make -y` (éviter GnuWin32 via winget) |
| Flow 02 / 06 sans données Bronze | Relancer avec `allow_download=true` |
| Flow 03 : Parquet introuvable | Vérifier `gsutil ls …/parquet/` ; ré-exécuter 02 |
| Streamlit vide | Gold non peuplé → terminer 04 ; pas un bug d’UI |
| Auth GCP dans Kestra | Resecrétiser `GCP_CREDS` ; relancer `setup-kestra-secret` |
| Image Kestra sans `huggingface_hub` | Rebuild : `scripts/launch.*` ou `docker compose up -d --build` |
| Inputs flow rejetés | Utiliser le type **`BOOL`**, pas `BOOLEAN` |

---

## Documentation complémentaire

| Document | Contenu |
|----------|---------|
| `orchestration/README.md` | Détail des flows |
| `terraform/README.md` | Ressources GCP |
| `docs/` | Notes d’architecture / qualité |
| `docs/migration/ENTSOE_AUDIT_AND_PLAN.md` | Historique technique de bascule source (audit / plan) |

---

*Smart Energy Analytics — Groupe 4 · UPC-FASI · 2026*
