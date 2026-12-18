# =============================================================================
# Smart Energy Analytics — versions Terraform / providers (épinglées)
# Capstone UPC-FASI | Groupe 4 | 2026
# =============================================================================

terraform {
  required_version = ">= 1.5.0, < 2.0.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.40"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}
