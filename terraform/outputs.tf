# =============================================================================
# Smart Energy Analytics — outputs Terraform
# Capstone UPC-FASI | Groupe 4 | 2026
# =============================================================================

output "project_id" {
  description = "Projet GCP utilisé."
  value       = var.project_id
}

output "bronze_bucket_name" {
  description = "Nom du bucket GCS Bronze."
  value       = google_storage_bucket.bronze.name
}

output "bronze_bucket_url" {
  description = "URI gs:// du bucket Bronze."
  value       = "gs://${google_storage_bucket.bronze.name}"
}

output "bq_raw_dataset" {
  description = "Dataset BigQuery RAW."
  value       = google_bigquery_dataset.raw.dataset_id
}

output "bq_silver_dataset" {
  description = "Dataset BigQuery SILVER."
  value       = google_bigquery_dataset.silver.dataset_id
}

output "bq_gold_dataset" {
  description = "Dataset BigQuery GOLD."
  value       = google_bigquery_dataset.gold.dataset_id
}

output "bq_location" {
  description = "Localisation BigQuery."
  value       = var.location
}

output "gcs_bronze_prefixes" {
  description = "Préfixes logiques Bronze ENTSO-E (actual_load)."
  value = [
    "bronze/entsoe/actual_load/source/",
    "bronze/entsoe/actual_load/parquet/",
    "bronze/entsoe/actual_load/manifests/",
    "bronze/entsoe/actual_load/reports/",
  ]
}
