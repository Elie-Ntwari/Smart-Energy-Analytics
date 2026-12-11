# Responsabilités des dossiers

Document de référence — Phase 1 (cadrage & initialisation).  
Capstone Big Data Analytics · UPC-FASI · Master 1 · Groupe 4 · 2026.

| Dossier | Responsabilité | Versionné dans Git ? |
|---------|----------------|----------------------|
| `config/` | Paramètres non secrets (chemins logiques, profils, constantes partagées). | Oui (sans secrets) |
| `data/raw/` | Extractions brutes locales depuis London Datastore (staging disque). | Non (données) — structure oui |
| `data/bronze/` | Cache / copie locale de la couche Bronze (Parquet). Le Bronze cloud cible est GCS/S3. | Non (données) — structure oui |
| `data/silver/` | Cache locale éventuelle de tables Silver (hors BigQuery). | Non (données) — structure oui |
| `data/gold/` | Cache locale éventuelle de marts Gold (hors BigQuery). | Non (données) — structure oui |
| `ingestion/` | Code d’extraction, validation minimale et chargement Bronze. | Oui (code seulement) |
| `orchestration/` | Flows / DAGs Kestra (ou Airflow) : planification, retries, idempotence. | Oui |
| `streaming/` | Producers / consumers pour simulation streaming (phase optionnelle). | Oui (squelette) |
| `terraform/` | Provisionnement IaC : buckets lake, datasets BigQuery, IAM de base. | Oui (sans state/tfvars secrets) |
| `dbt/models/staging/` | Modèles `stg_*` : typage, renommage, nettoyage léger. | Oui |
| `dbt/models/intermediate/` | Modèles `int_*` : jointures et règles métier intermédiaires. | Oui |
| `dbt/models/marts/` | Faits (`fact_*`) et dimensions (`dim_*`) — couche Gold analytique. | Oui |
| `dbt/tests/` | Tests dbt personnalisés (intégrité, règles métier). | Oui |
| `dbt/macros/` | Macros SQL réutilisables dbt. | Oui |
| `dashboard/` | Application Streamlit de restitution décisionnelle (demande / pointes / profils). | Oui |
| `docs/` | Architecture, cadrage, captures (lineage, dashboard). | Oui |
| `docs/cadrage/` | Fiche de cadrage Word (vision métier RDC / dataset UK). | Oui |
| `docs/architecture/` | Diagrammes et notes d’architecture Modern Data Stack. | Oui |
| `docs/assets/` | Illustrations génériques et attributions. | Oui |
| `tests/` | Tests pytest unitaires / intégration hors dbt. | Oui |

## Fichiers racine

| Fichier | Rôle |
|---------|------|
| `README.md` | Rapport technique d’ingénierie et mode d’emploi |
| `.gitignore` | Exclusion données volumineuses, secrets, artefacts locaux |
| `.env.example` | Modèle de variables d’environnement (aucune clé réelle) |
| `docker-compose.yml` | Conteneurisation locale des services (squelette Phase 1) |
| `Makefile` | Automatisation des commandes usuelles du cycle de vie |
| `requirements.txt` | Dépendances Python de départ |
