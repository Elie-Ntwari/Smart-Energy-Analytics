# =============================================================================
# Smart Energy Analytics — variables Terraform
# Capstone UPC-FASI | Groupe 4 | 2026
# =============================================================================

variable "project_id" {
  description = "Identifiant du projet GCP existant (ne pas créer un nouveau projet)."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", var.project_id))
    error_message = "project_id doit être un ID de projet GCP valide."
  }
}

variable "project_number" {
  description = "Numéro numérique du projet GCP (utilisé comme suffixe de bucket)."
  type        = string

  validation {
    condition     = can(regex("^[0-9]+$", var.project_number))
    error_message = "project_number doit contenir uniquement des chiffres."
  }
}

variable "region" {
  description = "Région GCP pour les ressources régionales."
  type        = string
  default     = "us-central1"
}

variable "location" {
  description = "Localisation multi-région BigQuery / bucket (ex. US)."
  type        = string
  default     = "US"

  validation {
    condition     = contains(["US", "EU", "ASIA"], upper(var.location)) || length(var.location) > 0
    error_message = "location doit être une localisation BigQuery/GCS valide (ex. US, EU, us-central1)."
  }
}

variable "bronze_bucket_name" {
  description = "Nom globalement unique du bucket Bronze. Laisser vide pour générer sea-bronze-<project_number>."
  type        = string
  default     = ""
}

variable "bq_raw_dataset" {
  description = "Dataset BigQuery couche RAW."
  type        = string
  default     = "sea_raw"

  validation {
    condition     = can(regex("^[a-zA-Z0-9_]+$", var.bq_raw_dataset))
    error_message = "bq_raw_dataset : caractères alphanumériques et underscore uniquement."
  }
}

variable "bq_silver_dataset" {
  description = "Dataset BigQuery couche SILVER."
  type        = string
  default     = "sea_silver"

  validation {
    condition     = can(regex("^[a-zA-Z0-9_]+$", var.bq_silver_dataset))
    error_message = "bq_silver_dataset : caractères alphanumériques et underscore uniquement."
  }
}

variable "bq_gold_dataset" {
  description = "Dataset BigQuery couche GOLD."
  type        = string
  default     = "sea_gold"

  validation {
    condition     = can(regex("^[a-zA-Z0-9_]+$", var.bq_gold_dataset))
    error_message = "bq_gold_dataset : caractères alphanumériques et underscore uniquement."
  }
}

variable "force_destroy_bucket" {
  description = <<-EOT
    Si true, Terraform pourra détruire le bucket même s'il contient des objets.
    Laisser false en production académique. Le nettoyage doit être volontaire
    (voir docs/operations/cleanup.md).
  EOT
  type        = bool
  default     = false
}

variable "labels" {
  description = "Labels communs appliqués aux ressources."
  type        = map(string)
  default = {
    project     = "smart-energy-analytics"
    group       = "groupe4"
    institution = "upc-fasi"
    year        = "2026"
    managed_by  = "terraform"
  }
}
