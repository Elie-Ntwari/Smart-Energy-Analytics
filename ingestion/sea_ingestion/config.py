"""Chargement de la configuration depuis l'environnement / .env."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


def _repo_root() -> Path:
    # ingestion/sea_ingestion/config.py → racine dépôt
    return Path(__file__).resolve().parents[2]


def load_env(env_file: str | Path | None = None) -> None:
    """Charge .env sans écraser les variables déjà définies dans le process."""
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
    local_raw_dir: Path
    local_bronze_dir: Path
    local_reports_dir: Path
    figshare_article_id: str
    figshare_doi: str
    article_doi: str
    allow_download: bool
    credentials_path: str | None

    @property
    def gcs_source_prefix(self) -> str:
        return "bronze/heew/source/"

    @property
    def gcs_parquet_prefix(self) -> str:
        return "bronze/heew/parquet/"

    @property
    def gcs_metadata_prefix(self) -> str:
        return "bronze/heew/metadata/"

    @property
    def gcs_reports_prefix(self) -> str:
        return "bronze/heew/reports/"


def get_settings() -> Settings:
    load_env()
    root = _repo_root()

    def p(key: str, default: str = "") -> str:
        return os.getenv(key, default).strip()

    raw_dir = Path(p("LOCAL_RAW_DIR", str(root / "data" / "raw" / "heew")))
    bronze_dir = Path(p("LOCAL_BRONZE_DIR", str(root / "data" / "bronze")))
    reports_dir = Path(p("LOCAL_REPORTS_DIR", str(root / "data" / "reports")))

    return Settings(
        project_id=p("GCP_PROJECT_ID"),
        region=p("GCP_REGION", "us-central1"),
        location=p("GCP_LOCATION", p("BQ_LOCATION", "US")),
        bucket_name=p("GCP_BUCKET_NAME"),
        bq_raw=p("BQ_RAW_DATASET", "sea_raw"),
        bq_silver=p("BQ_SILVER_DATASET", "sea_silver"),
        bq_gold=p("BQ_GOLD_DATASET", "sea_gold"),
        local_raw_dir=raw_dir,
        local_bronze_dir=bronze_dir,
        local_reports_dir=reports_dir,
        figshare_article_id=p("DATA_SOURCE_FIGSHARE_ARTICLE_ID", "28425647"),
        figshare_doi=p(
            "DATA_SOURCE_FIGSHARE_DOI",
            "https://doi.org/10.6084/m9.figshare.28425647",
        ),
        article_doi=p(
            "DATA_SOURCE_ARTICLE_DOI",
            "https://doi.org/10.1038/s41597-025-06010-8",
        ),
        allow_download=p("HEEW_ALLOW_DOWNLOAD", "false").lower() in {"1", "true", "yes"},
        credentials_path=p("GCP_CREDENTIALS_PATH") or p("GOOGLE_APPLICATION_CREDENTIALS") or None,
    )


# Colonnes documentées par Dong et al. (2025), Table 2 — à confirmer à l'inspection.
# Ne pas inventer de colonnes absentes de la publication.
EXPECTED_ENERGY_COLUMNS = [
    "Year",
    "Month",
    "Day",
    "Hour",
    "Weekday",
    "Electricity",
    "PV",
    "Cooling",
    "Heat",
    "Total Energy",
    "Emission",
]

# Variables météo citées dans la publication (en-têtes exacts à confirmer à l'inspection).
EXPECTED_WEATHER_VARIABLES_DOC = [
    "temperature",
    "dew point",
    "humidity",
    "wind speed",
    "wind gust",
    "pressure",
    "precipitation",
]
