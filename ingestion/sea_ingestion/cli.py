"""CLI ingestion ENTSO-E Actual Load — uv run python -m sea_ingestion …"""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .bq_load import load_entsoe_actual_load
from .config import get_settings
from .entsoe_pipeline import run_bronze_pipeline, run_inspection
from .infra_check import check_gcp_resources
from .report import build_ingestion_report, write_report


def _print_json(obj: object) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))


def cmd_meta(_: argparse.Namespace) -> int:
    return cmd_inspect(argparse.Namespace(revision=None))


def cmd_inspect(args: argparse.Namespace) -> int:
    try:
        discovery = run_inspection(revision=args.revision)
        _print_json(
            {
                "commit_sha": discovery["commit_sha"],
                "file_count": discovery["file_count"],
                "repo_id": discovery["repo_id"],
                "config": discovery["config"],
            }
        )
        return 0
    except Exception as exc:
        print(f"ERREUR inspect : {exc}", flush=True)
        return 1


def cmd_check_infra(_: argparse.Namespace) -> int:
    result = check_gcp_resources()
    _print_json(result)
    return 0 if result.get("ok") else 1


def cmd_bronze_pipeline(args: argparse.Namespace) -> int:
    try:
        manifest = run_bronze_pipeline(
            ingest_mode=args.mode,
            revision=args.revision,
        )
        _print_json(
            {
                "status": manifest.get("status"),
                "ingest_mode": manifest.get("ingest_mode"),
                "commit_sha": manifest.get("commit_sha"),
                "validated_file_count": manifest.get("validated_file_count"),
                "total_rows": manifest.get("total_rows"),
            }
        )
        return 0 if manifest.get("status") == "SUCCESS" else 1
    except Exception as exc:
        print(f"ERREUR bronze-pipeline : {exc}", flush=True)
        return 1


def cmd_load_bq(_: argparse.Namespace) -> int:
    settings = get_settings()
    try:
        result = load_entsoe_actual_load(settings=settings)
        write_report(
            build_ingestion_report(stage="load_bq", details=result),
            settings.local_reports_dir / "report_load_bq.json",
        )
        _print_json(result)
        return 0
    except (FileNotFoundError, RuntimeError) as exc:
        print(f"ERREUR load-bq : {exc}", flush=True)
        return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sea-ingest",
        description="Ingestion ENTSO-E Actual Load — Smart Energy Analytics",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_meta = sub.add_parser("meta", help="Alias de inspect (métadonnées HF)")
    p_meta.set_defaults(func=cmd_meta)

    p_inv = sub.add_parser("inspect", help="Lister les Parquet actual_load + commit SHA")
    p_inv.add_argument("--revision", default=None, help="Révision HF (défaut: HF_REVISION/main)")
    p_inv.set_defaults(func=cmd_inspect)

    # Compat alias
    p_old = sub.add_parser("inventaire", help="Alias de inspect")
    p_old.add_argument("--revision", default=None)
    p_old.set_defaults(func=cmd_inspect)

    p_chk = sub.add_parser("check-infra", help="Vérifier bucket GCS + datasets BigQuery")
    p_chk.set_defaults(func=cmd_check_infra)

    p_br = sub.add_parser(
        "bronze-pipeline",
        help="Download HF → validate → GCS Bronze + manifeste",
    )
    p_br.add_argument(
        "--mode",
        choices=["all", "sample_5"],
        default="all",
        help="all = tous les shards ; sample_5 = 5 fichiers (refill si déjà présents)",
    )
    p_br.add_argument("--revision", default=None)
    p_br.set_defaults(func=cmd_bronze_pipeline)

    p_bq = sub.add_parser("load-bq", help="Parquet GCS → BigQuery sea_raw.entsoe_actual_load")
    p_bq.set_defaults(func=cmd_load_bq)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
