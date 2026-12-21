# Audit du dépôt — Smart Energy Analytics

**Date :** 2026-12-18  
**Auteur :** Agent Data Engineering (sous direction Groupe 4)  
**Périmètre :** inspection statique uniquement — aucune exécution ni déploiement.

---

## 1. État actuel

Le dépôt est un **squelette Phase 1 (cadrage)** solide sur le plan métier et académique, mais **non opérationnel** sur le plan technique.

| Zone | État | Commentaire |
|------|------|-------------|
| README + docs cadrage/architecture | Complet (cadrage) | Problématique, HEEW, limites RDC/ASU, star schema conceptuel |
| `config/project.yaml` | Complet (non secret) | Décisions MDS validées |
| Terraform | Placeholder | Pas de provider, pas de ressources |
| Docker Compose | Placeholder | Uniquement `init-placeholder` (profile `init`) |
| `.env` / `.env.example` | Partiel | Noms datasets/région divergents de la cible GCP |
| dbt | Squelette | `dbt_project.yml` minimal, pas de modèles SQL |
| Orchestration | Vide | README uniquement |
| Dashboard | Vide | README uniquement |
| Ingestion Python | Absente | Référencée dans Makefile mais dossier inexistant |
| CI GitHub Actions | Vide | `.gitkeep` seulement |
| Makefile | Catalogue Phase 1 | Cibles non fonctionnelles |
| `pyproject.toml` + `uv.lock` | Actuel | uv uniquement (plus de requirements.txt) |
| Streaming | Réservé | Correctement marqué optionnel |

---

## 2. Éléments à conserver

- Documentation de cadrage Word + diagramme PNG Groupe 4
- `docs/architecture/overview.md`, `medallion.md`
- `config/project.yaml` (vision, dataset, architecture)
- Décisions : batch Kestra + Python/Pandas, Bronze GCS Parquet, Silver/Gold BigQuery, dbt, Streamlit
- Règles scientifiques HEEW (hiérarchie, imputations, GES estimés, pas de confusion RDC)
- Guide examen PDF et badges README
- Dossier `streaming/` comme option non activée

---

## 3. Éléments à corriger

| Problème | Détail |
|----------|--------|
| Datasets BQ | `.env` utilise `energy_staging` / `energy_marts` → cible : `sea_raw` / `sea_silver` / `sea_gold` |
| Région GCP | `.env` = `europe-west1` → cible projet : `us-central1` / location `US` |
| Buckets | Trois buckets Bronze/Silver/Gold dans `.env` → un bucket Bronze GCS + datasets BQ |
| Secrets Kestra | Pas de `SECRET_GCP_CREDS` ni script Base64 |
| Compose | Services commentés, image `latest` non pinnée |
| Makefile | Cibles Unix (`test -f`, `find`) peu adaptées à PowerShell Windows |
| Phase badge | README encore « Phase 1 » alors que l’implémentation démarre |
| Commentaire `.env` | Mention erronée « London Datastore » dans `.env` local |

---

## 4. Éléments manquants (avant implémentation)

- Terraform réel (`versions.tf`, GCS, BigQuery, variables, outputs, tfvars.example)
- Stack Docker (Kestra v1.1 + Postgres + app Python + Streamlit)
- Package d’ingestion HEEW (Figshare, inspect, parquet, GCS, BQ, rapports)
- Flows Kestra déclaratifs
- Modèles dbt staging / intermediate / marts + tests
- Application Streamlit Gold
- pytest + CI GitHub Actions
- Docs opérationnelles (ingestion, sécurité, décisions, data dictionary)
- `pyproject.toml` (uv) + Dockerfiles
- Script PowerShell `setup-kestra-secret.ps1`

---

## 5. Architecture technique retenue

```text
HEEW (Figshare) → Python/Pandas (inspection + ingestion)
       → Bronze GCS (CSV source + Parquet + metadata + reports)
       → BigQuery sea_raw
       → dbt → sea_silver → sea_gold
       → Streamlit (lecture Gold uniquement)
Orchestration : Kestra v1.1 (flows manuels pour démo)
IaC : Terraform (bucket + 3 datasets BQ)
Runtime : Docker Compose (.env centralisé)
```

---

## 6. Ordre d’implémentation

1. Secrets / `.env` / `.gitignore` / script Kestra  
2. Terraform  
3. `pyproject.toml` + Docker Compose + Dockerfiles  
4. Module ingestion  
5. dbt  
6. Flows Kestra  
7. Dashboard Streamlit  
8. pytest + CI + Makefile  
9. README manuel de reproduction + docs complémentaires  

**Règle :** aucune commande de déploiement/exécution par l’agent ; l’humain valide chaque étape.
