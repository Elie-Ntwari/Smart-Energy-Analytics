"""
CLI d'ingestion HEEW.

Exemples (documentés — à lancer par l'humain) :
  uv run python -m sea_ingestion meta
  uv run python -m sea_ingestion inventaire
  uv run python -m sea_ingestion download --allow-download
  uv run python -m sea_ingestion convert
  uv run python -m sea_ingestion upload-gcs
  uv run python -m sea_ingestion load-bq
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .bq_load import load_all_levels, load_level_from_gcs
from .config import get_settings
from .convert import convert_directory
from .figshare import download_files, fetch_article_metadata, save_metadata
from .gcs_upload import upload_tree
from .inspect_data import inventaire, write_inventory
from .report import build_ingestion_report, write_report
from .validate import validate_csv_file


def _print_json(obj: object) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))


def cmd_meta(_: argparse.Namespace) -> int:
    settings = get_settings()
    meta = fetch_article_metadata(settings=settings)
    out = settings.local_reports_dir / "metadata"
    path = save_metadata(meta, out, settings=settings)
    files = meta.get("files") or []
    summary = {
        "title": meta.get("title"),
        "figshare_id": settings.figshare_article_id,
        "n_files": len(files),
        "saved": str(path),
        "doi": settings.figshare_doi,
    }
    _print_json(summary)
    return 0


def cmd_inventaire(args: argparse.Namespace) -> int:
    settings = get_settings()
    payload = inventaire(settings=settings, limit=args.limit)
    out = settings.local_reports_dir / "inventory_heew.json"
    write_inventory(payload, out)
    write_report(
        build_ingestion_report(stage="inspect", details={"inventory_path": str(out), "file_count": payload["file_count"]}),
        settings.local_reports_dir / "report_inspect.json",
    )
    print(f"Inventaire écrit : {out} ({payload['file_count']} fichiers)")
    return 0


def cmd_download(args: argparse.Namespace) -> int:
    settings = get_settings()
    meta = fetch_article_metadata(settings=settings)
    save_metadata(meta, settings.local_reports_dir / "metadata", settings=settings)
    results = download_files(
        meta,
        settings.local_raw_dir,
        allow_download=True if args.allow_download else None,
        settings=settings,
        name_filter=args.filter,
    )
    report = build_ingestion_report(
        stage="download",
        details={"files": [{"name": r["name"], "status": r["status"], "sha256": r["sha256"], "size": r["size"]} for r in results]},
    )
    write_report(report, settings.local_reports_dir / "report_download.json")
    print(f"Téléchargement terminé : {len(results)} fichier(s). Rapport : report_download.json")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    settings = get_settings()
    files = sorted(settings.local_raw_dir.glob("*.csv"))
    if args.limit:
        files = files[: args.limit]
    results = [validate_csv_file(p) for p in files]
    out = settings.local_reports_dir / "report_validate.json"
    write_report(build_ingestion_report(stage="validate", details={"results": results}), out)
    ok = sum(1 for r in results if r.get("ok"))
    print(f"Validation : {ok}/{len(results)} OK — {out}")
    return 0 if ok == len(results) else 1


def cmd_convert(args: argparse.Namespace) -> int:
    settings = get_settings()
    out_dir = settings.local_bronze_dir / "parquet"
    results = convert_directory(
        settings.local_raw_dir,
        out_dir,
        level_filter=args.level,
        limit=args.limit,
    )
    write_report(
        build_ingestion_report(stage="convert", details={"results": results}),
        settings.local_reports_dir / "report_convert.json",
    )
    print(f"Conversion : {len(results)} fichier(s) → {out_dir}")
    return 0


def cmd_upload_gcs(args: argparse.Namespace) -> int:
    settings = get_settings()
    results = []
    # Sources CSV
    if not args.parquet_only:
        results.extend(
            upload_tree(
                settings.local_raw_dir,
                settings.gcs_source_prefix,
                pattern="*.csv",
                settings=settings,
            )
        )
    # Parquet
    parquet_root = settings.local_bronze_dir / "parquet"
    if parquet_root.exists():
        results.extend(
            upload_tree(
                parquet_root,
                settings.gcs_parquet_prefix,
                pattern="**/*.parquet",
                settings=settings,
            )
        )
    # Rapports / metadata
    if settings.local_reports_dir.exists():
        results.extend(
            upload_tree(
                settings.local_reports_dir,
                settings.gcs_reports_prefix,
                pattern="**/*",
                settings=settings,
            )
        )
    write_report(
        build_ingestion_report(stage="upload_gcs", details={"uploads": results}),
        settings.local_reports_dir / "report_upload_gcs.json",
    )
    print(f"Upload GCS : {len(results)} objet(s)")
    return 0


def cmd_load_bq(args: argparse.Namespace) -> int:
    settings = get_settings()
    if args.level:
        results = [load_level_from_gcs(args.level, settings=settings)]
    else:
        results = load_all_levels(settings=settings)
    write_report(
        build_ingestion_report(stage="load_bq", details={"loads": results}),
        settings.local_reports_dir / "report_load_bq.json",
    )
    _print_json(results)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sea-ingest",
        description="Ingestion HEEW — Smart Energy Analytics (Groupe 4 UPC)",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_meta = sub.add_parser("meta", help="Récupérer les métadonnées Figshare (sans télécharger les données)")
    p_meta.set_defaults(func=cmd_meta)

    p_inv = sub.add_parser("inventaire", help="Inventorier les CSV locaux")
    p_inv.add_argument("--limit", type=int, default=None)
    p_inv.set_defaults(func=cmd_inventaire)

    p_dl = sub.add_parser("download", help="Télécharger HEEW depuis Figshare (volontaire)")
    p_dl.add_argument("--allow-download", action="store_true", help="Autorisation explicite")
    p_dl.add_argument("--filter", type=str, default=None, help="Filtre de nom (ex. BN001, weather)")
    p_dl.set_defaults(func=cmd_download)

    p_val = sub.add_parser("validate", help="Valider un échantillon des CSV")
    p_val.add_argument("--limit", type=int, default=None)
    p_val.set_defaults(func=cmd_validate)

    p_conv = sub.add_parser("convert", help="CSV → Parquet Bronze local")
    p_conv.add_argument("--level", choices=["building", "community", "region", "weather"], default=None)
    p_conv.add_argument("--limit", type=int, default=None)
    p_conv.set_defaults(func=cmd_convert)

    p_up = sub.add_parser("upload-gcs", help="Upload Bronze vers GCS")
    p_up.add_argument("--parquet-only", action="store_true")
    p_up.set_defaults(func=cmd_upload_gcs)

    p_bq = sub.add_parser("load-bq", help="Charger Parquet GCS → BigQuery RAW")
    p_bq.add_argument("--level", choices=["building", "community", "region", "weather"], default=None)
    p_bq.set_defaults(func=cmd_load_bq)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
