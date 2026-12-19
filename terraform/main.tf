# =============================================================================
# Smart Energy Analytics — ressources GCP (Bronze GCS + datasets BigQuery)
# Capstone UPC-FASI | Groupe 4 | 2026
#
# Ne crée PAS de compte de service : utiliser le SA existant du développeur.
# Les APIs GCS / BigQuery doivent être activées sur le projet (voir README).
# =============================================================================

locals {
  bronze_bucket = trimspace(var.bronze_bucket_name) != "" ? var.bronze_bucket_name : "sea-bronze-${var.project_number}"

  common_labels = var.labels
}

# -----------------------------------------------------------------------------
# Data Lake Bronze — Cloud Storage
# -----------------------------------------------------------------------------
resource "google_storage_bucket" "bronze" {
  name                        = local.bronze_bucket
  project                     = var.project_id
  location                    = var.location
  storage_class               = "STANDARD"
  uniform_bucket_level_access = true
  force_destroy               = var.force_destroy_bucket

  versioning {
    enabled = true
  }

  # Rétention soft-delete courte pour éviter les coûts accidentels, sans
  # autoriser une destruction silencieuse des objets (force_destroy=false).
  soft_delete_policy {
    retention_duration_seconds = 604800 # 7 jours
  }

  labels = local.common_labels

  lifecycle {
    prevent_destroy = false # géré via force_destroy + documentation cleanup
  }
}

# Préfixes logiques documentés (objets créés à l'ingestion ; marqueurs optionnels)
resource "google_storage_bucket_object" "bronze_markers" {
  for_each = toset([
    "bronze/entsoe/actual_load/source/.keep",
    "bronze/entsoe/actual_load/parquet/.keep",
    "bronze/entsoe/actual_load/manifests/.keep",
    "bronze/entsoe/actual_load/reports/.keep",
  ])

  name    = each.value
  bucket  = google_storage_bucket.bronze.name
  content = "Smart Energy Analytics — prefix marker\n"
}

# -----------------------------------------------------------------------------
# Data Warehouse — BigQuery datasets
# -----------------------------------------------------------------------------
resource "google_bigquery_dataset" "raw" {
  dataset_id                 = var.bq_raw_dataset
  project                    = var.project_id
  location                   = var.location
  friendly_name              = "SEA RAW — ENTSO-E Actual Load"
  description                = "Couche RAW : ENTSO-E Actual Load importé depuis Bronze avec provenance. Ne pas servir au dashboard."
  delete_contents_on_destroy = false

  labels = merge(local.common_labels, { layer = "raw" })
}

resource "google_bigquery_dataset" "silver" {
  dataset_id                 = var.bq_silver_dataset
  project                    = var.project_id
  location                   = var.location
  friendly_name              = "SEA SILVER — cleaned / typed"
  description                = "Couche SILVER : typage, nettoyage, normalisation (dbt staging / intermediate)."
  delete_contents_on_destroy = false

  labels = merge(local.common_labels, { layer = "silver" })
}

resource "google_bigquery_dataset" "gold" {
  dataset_id                 = var.bq_gold_dataset
  project                    = var.project_id
  location                   = var.location
  friendly_name              = "SEA GOLD — marts métier"
  description                = "Couche GOLD : faits et dimensions dbt. Seule couche lue par Streamlit."
  delete_contents_on_destroy = false

  labels = merge(local.common_labels, { layer = "gold" })
}
