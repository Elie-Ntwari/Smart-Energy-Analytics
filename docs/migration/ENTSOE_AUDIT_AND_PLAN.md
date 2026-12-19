# Phase A — Audit & Phase B — Plan de migration

**Projet :** Smart Energy Analytics (SEA)  
**Cible :** ENTSO-E Actual Load (`hsilvosa/entsoe-day-ahead` · config `actual_load`)  
**Date :** 2026-12-19  
**Statut :** En attente de validation avant Phase C (code) / D (infra)

**Non exécuté dans cette phase :** téléchargement massif, flows Kestra complets, `terraform apply` / `destroy`.

---

## A.1 Architecture actuelle (à conserver)

```text
Kestra → Python (workdir /tmp) → GCS Bronze → BigQuery RAW
       → dbt Silver/Gold → Streamlit
Terraform = IaC | Docker Compose = runtime local | Make = ops | uv = deps
```

| Composant | État | Décision |
|-----------|------|----------|
| Terraform bucket `sea-bronze-*` + datasets `sea_raw/silver/gold` | Compatible | **Conserver** — adapter marqueurs de préfixe seulement |
| Kestra flows 00–06 | Spécifiques ancienne source | **Réécrire** logique / renommer 01–02 |
| Package `sea_ingestion` | Figshare / ZIP / CSV | **Remplacer** modules source |
| dbt models | Tables énergie bâtiments | **Remplacer** staging/marts |
| Streamlit | KPI bâtiments | **Réécrire** dashboard charge électrique |
| Docker Compose / Makefile / uv | Génériques | **Conserver** + script de lancement unique |

---

## A.2 Inventaire — éléments à retirer / remplacer

### Ingestion Python (`ingestion/sea_ingestion/`)

| Fichier | Action |
|---------|--------|
| `figshare.py` | **Supprimer** |
| `extract.py` (ZIP cleaned data) | **Supprimer** |
| `convert.py` (CSV→Parquet) | **Supprimer** (source déjà Parquet) |
| `hierarchy.py` (BN/CN) | **Supprimer** |
| `pipeline.py` | **Remplacer** par pipeline ENTSO-E |
| `bq_load.py` | **Réécrire** → `entsoe_actual_load` (+ staging) |
| `validate.py` / `inspect_data.py` | **Réécrire** pour schéma ENTSO-E |
| `cli.py` / `config.py` | **Réécrire** (HF repo, commit SHA, préfixes GCS) |
| `gcs_upload.py` / `hashing.py` / `infra_check.py` / `report.py` | **Conserver** (génériques) |

### Flows Kestra (`orchestration/flows/`)

| Actuel | Cible | Action |
|--------|-------|--------|
| `00_infrastructure_setup.yml` | idem | Adapter marqueurs GCS `bronze/entsoe/...` |
| `01_heew_inspection.yml` | `01_entsoe_inspection.yml` | Remplacer + supprimer ancien fichier |
| `02_heew_ingestion_bronze.yml` | `02_entsoe_ingestion_bronze.yml` | Remplacer |
| `03_bronze_to_bigquery_raw.yml` | idem id possible | Réécrire load RAW ENTSO-E |
| `04` / `05` | idem | OK structure ; dbt change en dessous |
| `06_pipeline_full.yml` | idem | Pointer vers nouveaux flowId 01/02 |

### dbt

| Élément | Action |
|---------|--------|
| `stg_heew_*`, `fact_*_energy_*`, `fact_weather_*`, `dim_building`, `dim_community` | **Supprimer** |
| `macros/heew_timestamp.sql` | **Supprimer** |
| `tests/assert_building_*`, `assert_no_cross_hierarchy_*` | **Supprimer** |
| `sources.yml` | **Réécrire** → `entsoe_actual_load` |
| Nouveaux : `stg_entsoe_actual_load`, `fact_electricity_load`, `dim_date/time/zone/country/resolution` | **Créer** |

### Dashboard

| Élément | Action |
|---------|--------|
| `dashboard/app.py` | **Réécrire** (Electricity Load Monitoring) |
| Imports `lib.bq` / forecast bâtiments | Adapter ou recréer `dashboard/lib/` |

### Docs / config

| Élément | Action |
|---------|--------|
| `README.md` | **Réécrire** (projet vierge ENTSO-E, sans récit de migration) |
| `docs/data_dictionary/heew_glossary.md` | Remplacer par glossaire ENTSO-E |
| `docs/decisions/adr-002-grain-hierarchy.md` | Remplacer (grain zone×timestamp) |
| `docs/cadrage`, architecture, ingestion, dbt, … | **Réécrire** |
| `config/project.yaml` | Dataset ENTSO-E, KPI charge |
| `.env.example` | Variables HF (repo, revision) ; retirer Figshare |

### Tests

| Actuel | Action |
|--------|--------|
| `test_hierarchy`, `test_extract`, `test_convert` | **Supprimer** |
| Nouveaux tests découverte HF, schéma Parquet, manifeste, checksums | **Créer** |

### Données GCP existantes (hors code)

| Ressource | Risque | Recommandation |
|-----------|--------|----------------|
| Objets `gs://…/bronze/heew/**` | Anciens Parquet | **Ne pas destroy bucket** ; laisser ou purger manuellement plus tard (hors Terraform destroy) |
| Tables `sea_raw.heew_*` | Obsolètes | Remplacer par `entsoe_actual_load` (staging→swap) ; tables HEEW à dropper **après** validation utilisateur |
| `sea_silver` / `sea_gold` modèles HEEW | Obsolètes | Recréés par nouveau `dbt build` |

---

## A.3 Terraform — audit

Ressources actuelles :

- `google_storage_bucket.bronze` → `sea-bronze-423037641046`
- Markers : `bronze/heew/{source,parquet,metadata,reports}/.keep`
- Datasets BQ : `sea_raw`, `sea_silver`, `sea_gold`

**Plan Terraform proposé (sans destroy) :**

1. Remplacer les markers `bronze/heew/...` par `bronze/entsoe/actual_load/{source,parquet,manifests,reports}/.keep`
2. **Aucun** changement de nom de bucket / datasets
3. `terraform plan` uniquement après validation ; **pas** de `destroy`
4. Si markers heew déjà dans le state : `terraform apply` les remplace (objets `.keep` ~0 octets) — **pas** de suppression du bucket ni des Parquet métier (non gérés par TF)

**Pas de reconstruction complète nécessaire.**

---

## A.4 Source cible (fiche — à vérifier à l’ingestion)

| Attribut | Publication (indicatif) |
|----------|-------------------------|
| Repo HF | `hsilvosa/entsoe-day-ahead` |
| Config | **`actual_load` uniquement** (pas `day_ahead_prices`) |
| Lignes | ~7 690 918 (à confirmer) |
| Période | 2015-01-01 → 2026-07-31 (à confirmer) |
| Zones / pays | 48 / 34 (à confirmer) |
| Format | Parquet |
| Unité source observée | `MAW` (= MW ENTSO-E) — conserver `unit_source`, documenter MW |
| Résolutions | PT15M, PT30M, PT60M |
| Licence | `other` — ne pas déclarer OSS sans vérif ENTSO-E |

Schéma colonnes : `record_id`, `timestamp_utc`, `zone_key`, `zone_name`, `country_code`, `eic_code`, `load`, `unit`, `resolution`, … (cf. mission §2.3).

---

## B.1 Plan de migration — phases

| Phase | Contenu | Prérequis |
|-------|---------|-----------|
| **C — Code** | Ingestion HF, flows, dbt, dashboard, tests, Makefile launch script | Validation de ce document |
| **D — Infra** | `terraform plan` (markers) ; apply **seulement** si tu autorises | Validation plan |
| **E — Docs** | README + docs/* comme projet ENTSO-E (sans allusion HEEW) | Après C |
| **F — Validation** | pytest ; pas de download massif sans ton OK | Après C |

---

## B.2 Fichiers à créer (Phase C)

```text
ingestion/sea_ingestion/
  huggingface_entsoe.py   # API HF : révision, liste data/actual_load/*.parquet
  entsoe_validate.py      # schéma, load>=0, résolutions, doublons record_id
  entsoe_pipeline.py      # discover → download → validate → GCS → manifeste
  manifest.py             # écriture manifeste SUCCESS seulement si complet

orchestration/flows/
  01_entsoe_inspection.yml
  02_entsoe_ingestion_bronze.yml
  (+ maj 00, 03, 04, 05, 06)

dbt/models/
  staging/stg_entsoe_actual_load.sql
  marts/facts/fact_electricity_load.sql
  marts/dimensions/dim_{date,time,zone,country,resolution}.sql

docs/data_dictionary/entsoe_actual_load_glossary.md
scripts/launch.ps1 + scripts/launch.sh   # up + URLs Kestra/Streamlit
tests/test_entsoe_*.py
```

---

## B.3 Ingestion — conception (Phase C)

1. Interroger HF (API) → commit SHA figé + liste `data/actual_load/**/*.parquet`
2. Workdir Kestra `/tmp/sea-work` (pas de download PC)
3. Download fichier/fichier, stream, retry backoff, SHA-256, taille
4. Validation PyArrow (schéma, lignes) — **pas** de reconversion CSV
5. Upload GCS : `bronze/entsoe/actual_load/{source,parquet,manifests,reports}/`
6. Skip si objet GCS même SHA + même commit
7. Manifeste final `status=SUCCESS` **uniquement** si tous les shards attendus OK
8. Inputs Kestra : `force_reingest` (BOOL), éventuellement `hf_revision`

Load BQ : staging → vérif counts vs manifeste → WRITE_TRUNCATE (ou MERGE sur `record_id` en mode incrémental).

---

## B.4 Dépendances uv

Ajouter (proposé) : `huggingface_hub` (listing + download).  
Régénérer `uv.lock`. Pas de `requirements.txt`.

---

## B.5 Makefile / script unique

- Conserver `make up` / `down` / `setup-secrets` / …
- Ajouter **`make launch`** + `scripts/launch.ps1` / `.sh` :
  - `docker compose up -d --build`
  - Afficher `http://localhost:8080` (Kestra) et `http://localhost:8501` (Streamlit)

---

## B.6 Risques

| Risque | Mitigation |
|--------|------------|
| Tables BQ HEEW encore présentes | Nouvelles tables ; drop HEEW **après** ton OK |
| Objets GCS `bronze/heew/` | Conservés ; purge manuelle optionnelle (pas TF destroy) |
| Download ~335 Mo + 7.6 M lignes | Timeouts flow 02 ; pas de run sans autorisation |
| Zones qui se chevauchent | Docs + dashboard : pas de somme européenne aveugle |
| Licence `other` | Documenter sans inventer une licence libre |
| HF `main` qui bouge | Pin commit SHA dans manifeste + input `hf_revision` |

---

## B.7 Critères de validation Phase C (après ton go)

- [ ] Aucune référence active HEEW dans code/docs « produit »
- [ ] Inspection HF sans download complet
- [ ] pytest verts (unitaires)
- [ ] Flow 03 refuse Bronze vide / manifeste non SUCCESS
- [ ] Streamlit état vide sans fausses données
- [ ] Terraform plan présenté avant apply markers

---

## Décision demandée

**Valides-tu ce plan pour lancer la Phase C (code) ?**

Points à confirmer explicitement plus tard (Phase D) :

1. Autorisation `terraform plan` puis éventuellement `apply` (markers GCS uniquement) ?
2. Autorisation de supprimer / ignorer les objets `bronze/heew/` et tables `heew_*` dans BQ ?
3. Autorisation d’un premier download Kestra `actual_load` (volume réel) ?
