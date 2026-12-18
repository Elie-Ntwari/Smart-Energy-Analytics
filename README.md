# Smart Energy Analytics

![UPC-FASI](https://img.shields.io/badge/UPC-FASI-0B3A5C?style=flat-square)
![Master 1](https://img.shields.io/badge/Master%201-Big%20Data%20Analytics-1B6CA8?style=flat-square)
![Groupe 4](https://img.shields.io/badge/Groupe-4-2E8B57?style=flat-square)
![HEEW](https://img.shields.io/badge/Dataset-HEEW-6B4C9A?style=flat-square)
![Stack](https://img.shields.io/badge/Stack-GCP%20%7C%20Kestra%20%7C%20dbt%20%7C%20Streamlit-C47A11?style=flat-square)

**Plateforme Big Data pour l’analyse, la prévision et l’optimisation de la consommation énergétique des bâtiments**

Valorisation stratégique : bâtiments en **République Démocratique du Congo**  
Terrain expérimental : dataset **HEEW** (Arizona State University, États-Unis) — *jamais assimilé à des mesures congolaises*

![Architecture HEEW — Modern Data Stack](docs/architecture/architecture_globale_heew.png)

> **Rôle de ce manuel :** permettre à un étudiant de cloner le dépôt et de reproduire la plateforme.  
> **Les commandes ci-dessous sont à exécuter par vous.** L’agent d’implémentation ne lance ni Terraform apply, ni Docker, ni téléchargement HEEW complet, ni dbt/Streamlit.

---

## 1. Présentation et problématique

**Smart Energy Analytics** centralise des séries horaires multi-énergies, météo et photovoltaïque pour :

- comprendre les profils de consommation ;
- anticiper les pointes ;
- évaluer la contribution solaire (si unités/périmètres compatibles) ;
- préparer des stratégies de gestion énergétique **méthodologiquement** transposables à des bâtiments en RDC.

> Ce n’est **pas** un système de pilotage du réseau SNEL.  
> C’est un **outil analytique** à l’échelle des **bâtiments**.

### Problématique

> Comment une plateforme Big Data exploitant des données temporelles multi-énergies, météorologiques et photovoltaïques de bâtiments peut-elle aider les gestionnaires d’infrastructures à comprendre les facteurs de consommation, anticiper les périodes de forte demande, évaluer la contribution de la production solaire et concevoir des stratégies de gestion énergétique adaptées aux bâtiments en RDC ?

### Groupe 4

| # | Nom |
|---|-----|
| 1 | **NTWARI BENITO ELIE** |
| 2 | **SEDOU DIANE LEGBIANE** |
| 3 | **LUMPUNGU YAKAHUMBU JOELSTONE** |

Titulaire : Professeur **Mukenze N.J.** — UPC-FASI Master 1 Big Data Analytics — 2026.

---

## 2. Dataset HEEW (scientifique)

| Élément | Détail |
|---------|--------|
| Nom | Hierarchical Energy, Emissions and Weather (HEEW) |
| Publication | Dong et al. (2025), *Scientific Data* |
| Article | https://doi.org/10.1038/s41597-025-06010-8 |
| Figshare | https://doi.org/10.6084/m9.figshare.28425647 |
| Code auteurs | https://github.com/hanjiang98/HEEW-dataset |
| Volume annoncé | ~11 987 328 enregistrements horaires |
| Périmètre | 147 bâtiments, 4 communautés, 1 région |
| Période | 2014-01-01 → 2022-12-31 |
| Fichiers | 152 CSV (`BN###`, `CN##`, `Total_energy`, `Total_weather`) |

Dictionnaire : [`docs/data_dictionary/heew_glossary.md`](docs/data_dictionary/heew_glossary.md).

---

## 3. Limites et précautions

1. **Géographie :** HEEW = ASU / USA, **pas** la RDC.  
2. **Hiérarchie :** ne jamais additionner bâtiment + communauté + région.  
3. **Disponibilité partielle :** PV, chauffage, refroidissement selon équipements.  
4. **Météo :** grain régional — ne pas inventer une météo « par bâtiment ».  
5. **GES :** `Emission` est **estimé**, pas mesuré bâtiment par bâtiment.  
6. **Imputations :** HEEW publié est une version nettoyée ; distinguer observé / imputé / absence structurelle dès que les flags le permettent.  
7. **Aucune colonne inventée** au-delà du glossaire publié + métadonnées d’ingestion.

---

## 4. Architecture globale

```text
HEEW (Figshare)
   → Python/Pandas (inspection, validation, Parquet)
   → Bronze GCS (source + parquet + metadata + reports)
   → BigQuery sea_raw
   → dbt → sea_silver → sea_gold
   → Streamlit (lecture Gold)
Orchestration : Kestra v1.1 (lancement manuel pour la démo)
IaC : Terraform (bucket Bronze + 3 datasets BQ)
```

Détails : [`docs/architecture/overview.md`](docs/architecture/overview.md) · Audit : [`docs/operations/audit_depot.md`](docs/operations/audit_depot.md).

---

## 5. Technologies (justification)

| Techno | Rôle |
|--------|------|
| Terraform | Provisionnement reproductible GCS + BigQuery |
| Docker Compose | Kestra, Postgres, outils, Streamlit |
| Kestra 1.1 | Orchestration visuelle pour la soutenance |
| Python / Pandas / PyArrow | Ingestion chunkée, contrôles scientifiques |
| GCS | Data Lake Bronze |
| BigQuery | RAW / SILVER / GOLD |
| dbt-bigquery | Typage, marts, tests, lineage |
| Streamlit + Plotly | Restitution décisionnelle |
| uv | Gestion des dépendances Python |
| GitHub Actions | CI uniquement (pas de déploiement cloud) |cccc

---

## 6. Arborescence commentée

```text
├── .github/workflows/ci.yml     # CI : pytest, YAML, compose, dbt parse
├── config/project.yaml          # Config non secrète
├── dashboard/                   # Streamlit (Gold)
├── dbt/                         # staging / intermediate / marts
├── docs/                        # cadrage, architecture, ops, sécurité…
├── ingestion/sea_ingestion/     # Package Python d’ingestion
├── orchestration/flows/         # Flows Kestra 01→06
├── scripts/                     # setup-kestra-secret.ps1, env-check.ps1
├── terraform/                   # IaC GCP
├── tests/                       # pytest (données synthétiques)
├── .env.example                 # Modèle sans secrets
├── docker-compose.yml
├── Makefile
├── pyproject.toml
└── README.md
```

---

## 7. Prérequis (Windows)

- Windows 10/11 + **PowerShell**
- **Docker Desktop** (backend WSL2 recommandé)
- **uv** : https://docs.astral.sh/uv/
- **Terraform** ≥ 1.5
- Compte GCP + clé JSON du SA déjà fourni (hors dépôt)
- Optionnel : Git Bash / Make pour les cibles `make`

Projet GCP :

| Variable | Valeur |
|----------|--------|
| `GCP_PROJECT_ID` | `project-0b3bad03-dba0-4bba-ac3` |
| `GCP_PROJECT_NUMBER` | `423037641046` |
| `GCP_REGION` | `us-central1` |
| `GCP_LOCATION` | `US` |
| Service account | `bigdata-examen-elie@project-0b3bad03-dba0-4bba-ac3.iam.gserviceaccount.com` |

---

## 8. Créer le `.env`

```powershell
cd C:\Users\...\Smart_Energy_Analytics
Copy-Item .env.example .env
# Le fichier .env est déjà pré-rempli avec le projet GCP Groupe 4.
# Éditez-le pour renseigner les chemins credentials.
```

**Résultat attendu :** fichier `.env` présent, non versionné.

---

## 9. Chemin JSON du service account

Dans `.env` :

```env
GCP_CREDENTIALS_PATH=C:\chemin\vers\bigdata-examen-elie.json
GOOGLE_APPLICATION_CREDENTIALS=C:\chemin\vers\bigdata-examen-elie.json
```

Ne jamais coller le contenu JSON dans Git.

**Vérification :**

```powershell
.\scripts\env-check.ps1
```

---

## 10. Secret Kestra (`SECRET_GCP_CREDS`)

```powershell
.\scripts\setup-kestra-secret.ps1
```

Le script : lit le chemin → vérifie JSON → Base64 → met à jour `.env` en UTF-8 sans BOM → **n’affiche pas** la clé.

**Après modification :** redémarrer Kestra pour recharger les secrets.

Dans les flows : `{{ secret('GCP_CREDS') }}` — jamais de secret en clair dans les YAML.

---

## 11–12. Terraform (init / plan / apply)

```powershell
cd terraform
Copy-Item terraform.tfvars.example terraform.tfvars
# Authentification : $env:GOOGLE_APPLICATION_CREDENTIALS = "...\sa.json"
terraform init
terraform fmt
terraform validate
terraform plan
# Après relecture du plan :
terraform apply
```

**APIs à vérifier** (Console GCP ou `gcloud services enable`) :

- `storage.googleapis.com`
- `bigquery.googleapis.com`

**Résultat attendu :**

- Bucket `sea-bronze-423037641046` (ou nom override)
- Datasets `sea_raw`, `sea_silver`, `sea_gold`

**Permissions IAM à confirmer** sur le SA : écriture GCS Bronze, jobUser + dataEditor BigQuery (voir [`docs/security/secrets.md`](docs/security/secrets.md)).

---

## 13. Docker Compose

```powershell
cd ..   # racine dépôt
docker compose config
docker compose up -d postgres kestra
```

**Résultat attendu :** conteneurs `sea-postgres`, `sea-kestra` healthy/up.  
**UI Kestra :** http://localhost:8080

```powershell
docker compose logs -f kestra
```

Arrêt :

```powershell
docker compose --profile tools --profile dashboard down
```

> Si `GCP_CREDENTIALS_PATH` est vide, les profils `tools` / `dashboard` (montage du JSON) échoueront — renseignez d’abord le chemin.

---

## 14. Kestra — import et exécution manuelle

1. Créer le namespace `sea` dans l’UI.  
2. Importer les YAML de `orchestration/flows/` (`01` … `06`).  
3. Pour la démo professeur : exécuter **manuellement** `06_pipeline_full`.  
4. Laisser `run_download=false` sauf téléchargement volontaire.

Aucune planification toutes les 2 minutes (dataset historique).

---

## 15. Inspection et téléchargement HEEW

```powershell
# Dépendances
uv sync
$env:PYTHONPATH = "ingestion"

# Métadonnées Figshare (léger)
uv run python -m sea_ingestion meta

# Inventaire des CSV déjà présents
New-Item -ItemType Directory -Force -Path data\raw\heew, data\bronze\parquet, data\reports | Out-Null
uv run python -m sea_ingestion inventaire

# Téléchargement VOLONTAIRE (complet ou filtré)
$env:HEEW_ALLOW_DOWNLOAD = "true"
uv run python -m sea_ingestion download --allow-download --filter BN001   # inspection
# uv run python -m sea_ingestion download --allow-download               # jeu complet
```

**Vérification :** fichiers dans `data/raw/heew/`, rapports dans `data/reports/`.

---

## 16. Bronze GCS

```powershell
uv run python -m sea_ingestion validate
uv run python -m sea_ingestion convert
uv run python -m sea_ingestion upload-gcs
```

**Vérification Console GCP :** préfixes `bronze/heew/source|parquet|metadata|reports/`.

---

## 17. BigQuery RAW / SILVER / GOLD

```powershell
uv run python -m sea_ingestion load-bq
cd dbt
# profiles.yml utilise les variables d'environnement
dbt deps
dbt debug
dbt build
dbt test
dbt docs generate
```

**Vérification :**

```sql
-- Exemple (Console BigQuery)
SELECT COUNT(*) FROM `project-0b3bad03-dba0-4bba-ac3.sea_raw.heew_building_energy_raw`;
SELECT building_id, COUNT(*) FROM `project-0b3bad03-dba0-4bba-ac3.sea_gold.fact_building_energy_hourly`
GROUP BY 1 LIMIT 20;
```

---

## 18. Dashboard Streamlit

```powershell
docker compose --profile dashboard up -d --build
# http://localhost:8501
```

Attendus : (1) série temporelle Electricity/PV, (2) comparaison bâtiments, états vides/erreur sans données fictives.

---

## 19. pytest

```powershell
$env:PYTHONPATH = "ingestion"
uv run pytest -q
```

Les tests utilisent des **données synthétiques** — ils ne remplacent pas HEEW.

---

## 20. CI/CD GitHub Actions

- **CI** (`.github/workflows/ci.yml`) : push/PR → uv/pytest → `docker compose config` → YAML Kestra → dbt parse best-effort.  
- **CD** : désactivé. Un push **ne** lance **pas** d’ingestion ni de ressources cloud.  
- Aucun secret GCP dans GitHub.

---

## 21. Dépannage

| Symptôme | Piste |
|----------|-------|
| `SECRET_GCP_CREDS` ignoré | Relancer `setup-kestra-secret.ps1` + restart Kestra |
| Compose volume credentials | `GCP_CREDENTIALS_PATH` vide ou chemin invalide |
| Kestra Docker tasks | Docker socket monté ; Docker Desktop démarré |
| dbt auth | `GOOGLE_APPLICATION_CREDENTIALS` + `GCP_PROJECT_ID` |
| Dashboard vide | Pipeline non exécuté / table Gold absente |
| Coûts BQ | Filtres période + cache Streamlit ; éviter `SELECT *` massifs |

---

## 22. Coûts et nettoyage

Voir [`docs/operations/cleanup.md`](docs/operations/cleanup.md).  
`force_destroy_bucket=false` par défaut. **Pas** de `terraform destroy` dans le Makefile.

---

## 23. Reproduction depuis un clone vierge (checklist)

1. `git clone` → `Copy-Item .env.example .env`  
2. Renseigner `GCP_CREDENTIALS_PATH`  
3. `.\scripts\setup-kestra-secret.ps1`  
4. `terraform init/plan/apply`  
5. `docker compose up -d postgres kestra`  
6. Importer flows → lancer `06_pipeline_full` (après download HEEW volontaire)  
7. Vérifier GCS + BQ  
8. `docker compose --profile dashboard up -d`  
9. `uv run pytest -q`  
10. Vérifier CI GitHub  

**Aucun résultat n’est « validé » tant que vous ne l’avez pas exécuté et confirmé.**

---

## 24. Préparation démo vidéo

1. Montrer le diagramme architecture + problématique (RDC vs ASU).  
2. UI Kestra : exécution manuelle `06_pipeline_full` et graphe des tâches.  
3. Console GCS Bronze + BigQuery Gold.  
4. Streamlit : 2 visualisations + rappel « données USA ».  
5. dbt docs / lineage.  
6. Mentionner limites scientifiques (hiérarchie, GES estimés).

---

## 25. Makefile (Git Bash / WSL)

```bash
make help
make setup
make env-check
make setup-secrets
make infra-plan
make up
make test
```

Équivalents PowerShell documentés ci-dessus si Make est indisponible.

---

## Documentation complémentaire

| Doc | Lien |
|-----|------|
| Audit dépôt | [`docs/operations/audit_depot.md`](docs/operations/audit_depot.md) |
| Secrets | [`docs/security/secrets.md`](docs/security/secrets.md) |
| Glossaire HEEW | [`docs/data_dictionary/heew_glossary.md`](docs/data_dictionary/heew_glossary.md) |
| ADR stack | [`docs/decisions/adr-001-stack.md`](docs/decisions/adr-001-stack.md) |
| Fiche cadrage | [`docs/cadrage/01_Fiche_de_cadrage_Groupe4_HEEW.docx`](docs/cadrage/01_Fiche_de_cadrage_Groupe4_HEEW.docx) |
| Architecture Word | [`docs/architecture/02_Architecture_globale_Groupe4_HEEW.docx`](docs/architecture/02_Architecture_globale_Groupe4_HEEW.docx) |
| Guide examen | [`guide-examen-big-data-upc-2026.pdf`](guide-examen-big-data-upc-2026.pdf) |

---

## Licence & mention académique

Projet académique **UPC-FASI 2026 — Groupe 4**.  
Toute communication doit rappeler : **données HEEW (ASU / USA) / valorisation méthodologique RDC**.
