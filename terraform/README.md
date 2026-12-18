# terraform/ — Infrastructure GCP (IaC)

Provisionne **uniquement** les ressources dédiées Smart Energy Analytics :

| Ressource | Rôle |
|-----------|------|
| Bucket GCS Bronze | Data Lake (`bronze/heew/...`) |
| Dataset `sea_raw` | BigQuery RAW |
| Dataset `sea_silver` | BigQuery SILVER |
| Dataset `sea_gold` | BigQuery GOLD |

Aucun compte de service n’est créé. Utiliser le SA existant :

`bigdata-examen-elie@project-0b3bad03-dba0-4bba-ac3.iam.gserviceaccount.com`

## Prérequis

1. [Terraform](https://developer.hashicorp.com/terraform/install) ≥ 1.5  
2. Authentification GCP (`gcloud auth application-default login` **ou** `GOOGLE_APPLICATION_CREDENTIALS`)  
3. APIs à vérifier / activer sur le projet (l’humain exécute) :
   - `storage.googleapis.com`
   - `bigquery.googleapis.com`
   - `iam.googleapis.com` (lecture / binding si besoin)

## Commandes (PowerShell, dossier `terraform/`)

```powershell
Copy-Item terraform.tfvars.example terraform.tfvars
terraform init
terraform fmt
terraform validate
terraform plan
# Après relecture du plan uniquement :
terraform apply
```

## Nettoyage

`force_destroy_bucket` reste `false` par défaut.  
Voir [`docs/operations/cleanup.md`](../docs/operations/cleanup.md).  
**Ne jamais** lancer `terraform destroy` sans confirmation explicite.
