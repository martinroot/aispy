from __future__ import annotations

import argparse
import asyncio
import csv
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import uvicorn

from .config import load_settings
from .db import Database
from .openrouter import Scanner
from .research import OpenRouterResearcher


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="openrouter-radar", description="Discover new OpenRouter apps")
    sub = parser.add_subparsers(dest="command", required=True)

    scan = sub.add_parser("scan", help="Collect marketplace and per-model app rankings")
    scan.add_argument("--no-models", action="store_true", help="Skip the per-model Top-5 sweep")
    scan.add_argument("--model-limit", type=int, default=0, help="0 means all models")
    scan.add_argument("--model-offset", type=int, default=0)
    scan.add_argument("--official-yesterday", action="store_true", help="Also query official daily dataset")

    research = sub.add_parser("research", help="Research discovered services with an OpenRouter model")
    research.add_argument("--app-id", type=int)
    research.add_argument("--limit", type=int, default=10)
    research.add_argument("--all", action="store_true", help="Include services no longer marked new")
    research.add_argument("--force", action="store_true", help="Overwrite successful research")
    research.add_argument("--mode", choices=["site", "search", "hybrid"], default="hybrid")
    research.add_argument("--model", default="", help="Override RESEARCH_MODEL")

    batch = sub.add_parser("research-batch", help="Research services through OpenRouter Batch API")
    batch.add_argument("--limit", type=int, default=5)
    batch.add_argument("--all", action="store_true")
    batch.add_argument("--force", action="store_true")
    batch.add_argument("--mode", choices=["site", "hybrid"], default="site")
    batch.add_argument("--model", default="openai/gpt-6-luna:batch")
    batch.add_argument("--poll-seconds", type=int, default=10)

    daemon = sub.add_parser("daemon", help="Repeat scan and optional research")
    daemon.add_argument("--interval", type=int, default=0, help="Seconds; 0 uses .env")
    daemon.add_argument("--model-limit", type=int, default=0)
    daemon.add_argument("--research-new", type=int, default=0)
    daemon.add_argument("--research-mode", choices=["site", "search", "hybrid"], default="hybrid")
    daemon.add_argument("--research-model", default="")

    serve = sub.add_parser("serve", help="Start the local web dashboard")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8787)
    serve.add_argument("--root-path", default="")

    export = sub.add_parser("export", help="Export the service list")
    export.add_argument("--format", choices=["json", "csv"], default="csv")
    export.add_argument("--output", default="")
    export.add_argument("--limit", type=int, default=10000)
    return parser


async def run_scan(args, scanner: Scanner, settings) -> dict:
    dates = None
    if args.official_yesterday:
        yesterday = (datetime.now(timezone.utc).date() - timedelta(days=1)).isoformat()
        dates = (yesterday, yesterday)
    report = await scanner.scan(
        scan_models=not args.no_models,
        model_limit=max(0, args.model_limit),
        model_offset=max(0, args.model_offset),
        official_dates=dates,
    )
    return report.__dict__


async def run_daemon(args, scanner: Scanner, researcher: OpenRouterResearcher, settings) -> None:
    interval = max(60, args.interval or settings.scan_interval_seconds)
    while True:
        report = await scanner.scan(scan_models=True, model_limit=max(0, args.model_limit))
        print(json.dumps(report.__dict__, ensure_ascii=False, indent=2), flush=True)
        if args.research_new > 0 and settings.openrouter_api_key:
            result = await researcher.research_batch(
                limit=args.research_new, only_new=True, force=False, mode=args.research_mode,
                model=args.research_model or None,
            )
            print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)
        await asyncio.sleep(interval)


def export_services(db: Database, fmt: str, output: str, limit: int) -> Path:
    rows = []
    remaining = max(1, limit)
    offset = 0
    while remaining > 0:
        batch = db.list_services(limit=min(1000, remaining), offset=offset)
        rows.extend(batch)
        if len(batch) < min(1000, remaining):
            break
        offset += len(batch)
        remaining -= len(batch)
    default_name = f"services.{fmt}"
    target = Path(output or default_name).resolve()
    if fmt == "json":
        target.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        fields = [
            "app_id", "title", "origin_url", "main_url", "description", "categories",
            "openrouter_created_at", "first_seen_at", "last_seen_at", "max_tokens",
            "max_requests", "model_count", "research_status", "main_feature", "core_idea",
        ]
        with target.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            for row in rows:
                row = dict(row)
                row["categories"] = ",".join(row.get("categories") or [])
                writer.writerow(row)
    return target


def main() -> None:
    args = build_parser().parse_args()
    settings = load_settings()
    db = Database(settings.database_path)
    db.initialize()
    scanner = Scanner(settings, db)
    researcher = OpenRouterResearcher(settings, db)

    if args.command == "scan":
        print(json.dumps(asyncio.run(run_scan(args, scanner, settings)), ensure_ascii=False, indent=2))
    elif args.command == "research":
        if args.app_id:
            service = db.get_service(args.app_id)
            if not service:
                print(f"App {args.app_id} not found", file=sys.stderr)
                raise SystemExit(2)
            try:
                result = asyncio.run(researcher.research(service, args.mode, model=args.model or None))
                print(json.dumps(result, ensure_ascii=False, indent=2))
            except Exception as exc:
                db.save_research_error(
                    args.app_id, args.model or settings.research_model, args.mode, str(exc)
                )
                raise
        else:
            result = asyncio.run(researcher.research_batch(
                limit=args.limit, only_new=not args.all, force=args.force, mode=args.mode,
                model=args.model or None,
            ))
            print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "research-batch":
        result = asyncio.run(researcher.research_batch_api(
            limit=max(1, min(args.limit, 1000)), only_new=not args.all,
            force=args.force, mode=args.mode, model=args.model,
            poll_seconds=max(1, min(args.poll_seconds, 300)),
        ))
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "daemon":
        asyncio.run(run_daemon(args, scanner, researcher, settings))
    elif args.command == "serve":
        uvicorn.run("radar.web:app", host=args.host, port=args.port, root_path=args.root_path, reload=False)
    elif args.command == "export":
        target = export_services(db, args.format, args.output, args.limit)
        print(target)


if __name__ == "__main__":
    main()
