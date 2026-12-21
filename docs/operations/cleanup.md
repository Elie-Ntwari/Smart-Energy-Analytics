# Nettoyage et coûts

## Coûts potentiels

- Stockage GCS Bronze (Parquet `actual_load`, environ 335 Mo en mode `all`)
- Stockage BigQuery RAW/SILVER/GOLD
- Requêtes BigQuery (dashboard : requêtes filtrées + cache Streamlit)
- Conteneurs locaux : coût machine uniquement

## Paramètre `force_destroy_bucket` — où le changer

| Fichier | Rôle |
|---------|------|
| **`terraform/terraform.tfvars`** | Valeur **active** lue par `terraform plan` / `apply` / `destroy` |
| `terraform/terraform.tfvars.example` | Modèle versionné (copié vers `terraform.tfvars`) |
| `terraform/variables.tf` | Déclaration de la variable (défaut `false`) |
| `terraform/main.tf` | `force_destroy = var.force_destroy_bucket` sur le bucket Bronze |

Par défaut : `force_destroy_bucket = false` → Terraform **ne peut pas** supprimer un bucket non vide.

### Activer temporairement (volontaire)

1. Éditer **`terraform/terraform.tfvars`** (pas seulement l’exemple).  
2. Mettre `force_destroy_bucket = true`.  
3. Exécuter explicitement `terraform destroy` dans `terraform/` (hors Makefile).  
4. Remettre `force_destroy_bucket = false` après usage.

**Aucune cible Makefile n’exécute `terraform destroy`.**

## Nettoyage volontaire (ordre recommandé)

1. Vider / supprimer les objets dans la Console GCS **ou** autoriser `force_destroy` comme ci-dessus.  
2. `cd terraform && terraform destroy` **uniquement** après confirmation explicite.  
3. Optionnel : supprimer datasets BigQuery via Console si hors state Terraform.  
4. Local : `docker compose down` + suppression de `data/` si besoin.

## CI vs CD

| CI (GitHub Actions) | CD |
|---------------------|----|
| pytest, YAML, compose config, dbt parse | Désactivé par défaut |
| Pas d’ingestion de données | Pas de terraform apply |
| Pas de credentials GCP | Activer seulement avec secrets dédiés |
