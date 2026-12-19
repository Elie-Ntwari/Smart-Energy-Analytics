"""Configuration depuis l'environnement / .env."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_env(env_file: str | Path | None = None) -> None:
    path = Path(env_file) if env_file else _repo_root() / ".env"
    if path.is_file():
        load_dotenv(path, override=False)


@dataclass(frozen=True)
class Settings:
    project_id: str
    region: str
    location: str
    bucket_name: str
    bq_raw: str
    bq_silver: str
    bq_gold: str
    work_dir: Path
    local_raw_dir: Path
    local_bronze_dir: Path
    local_reports_dir: Path
    hf_repo_id: str
    hf_config: str
    hf_revision: str
    credentials_path: str | None

    @property
    def gcs_prefix_root(self) -> str:
        return "bronze/entsoe/actual_load/"

    @property
    def gcs_source_prefix(self) -> str:
        return f"{self.gcs_prefix_root}source/"

    @property
    def gcs_parquet_prefix(self) -> str:
        return f"{self.gcs_prefix_root}parquet/"

    @property
    def gcs_manifests_prefix(self) -> str:
        return f"{self.gcs_prefix_root}manifests/"

    @property
    def gcs_reports_prefix(self) -> str:
        return f"{self.gcs_prefix_root}reports/"


def get_settings() -> Settings:
    load_env()

    def p(key: str, default: str = "") -> str:
        return os.getenv(key, default).strip()

    work = Path(p("SEA_WORK_DIR", p("LOCAL_DATA_DIR", "/tmp/sea-work")))
    return Settings(
        project_id=p("GCP_PROJECT_ID"),
        region=p("GCP_REGION", "us-central1"),
        location=p("GCP_LOCATION", p("BQ_LOCATION", "US")),
        bucket_name=p("GCP_BUCKET_NAME"),
        bq_raw=p("BQ_RAW_DATASET", "sea_raw"),
        bq_silver=p("BQ_SILVER_DATASET", "sea_silver"),
        bq_gold=p("BQ_GOLD_DATASET", "sea_gold"),
        work_dir=work,
        local_raw_dir=Path(p("LOCAL_RAW_DIR", str(work / "raw" / "entsoe"))),
        local_bronze_dir=Path(p("LOCAL_BRONZE_DIR", str(work / "bronze"))),
        local_reports_dir=Path(p("LOCAL_REPORTS_DIR", str(work / "reports"))),
        hf_repo_id=p("HF_REPO_ID", "hsilvosa/entsoe-day-ahead"),
        hf_config=p("HF_CONFIG", "actual_load"),
        hf_revision=p("HF_REVISION", "main"),
        credentials_path=p("GCP_CREDENTIALS_PATH") or p("GOOGLE_APPLICATION_CREDENTIALS") or None,
    )


# Colonnes minimales attendues (publication Hugging Face — à confirmer à l'inspection).
REQUIRED_COLUMNS = [
    "record_id",
    "timestamp_utc",
    "zone_key",
    "country_code",
    "load",
    "resolution",
]

ALLOWED_RESOLUTIONS = {"PT15M", "PT30M", "PT60M"}

# Table RAW cible
RAW_TABLE = "entsoe_actual_load"
RAW_STAGING_TABLE = "entsoe_actual_load_staging"
