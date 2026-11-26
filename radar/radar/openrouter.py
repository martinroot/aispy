from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import httpx

from .config import Settings
from .db import Database


PUBLIC_BASE = "https://openrouter.ai"
API_BASE = "https://openrouter.ai/api/v1"


@dataclass
class ScanReport:
    started_at: str
    finished_at: str = ""
    services_seen: int = 0
    new_services: int = 0
    models_scanned: int = 0
    model_errors: int = 0
    errors: list[str] = field(default_factory=list)


class OpenRouterClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.headers = {
            "User-Agent": settings.user_agent,
            "Accept": "application/json",
        }

    async def _get_json(
        self, client: httpx.AsyncClient, url: str,
        params: dict[str, Any] | None = None, authenticated: bool = False,
    ) -> dict[str, Any]:
        headers = dict(self.headers)
        if authenticated:
            if not self.settings.openrouter_api_key:
                raise RuntimeError("OPENROUTER_API_KEY is required for this endpoint")
            headers["Authorization"] = f"Bearer {self.settings.openrouter_api_key}"
        last_error: Exception | None = None
        for attempt in range(3):
            try:
                response = await client.get(url, params=params, headers=headers)
                response.raise_for_status()
                payload = response.json()
                if not isinstance(payload, dict):
                    raise ValueError(f"Unexpected response type from {url}")
                return payload
            except (httpx.HTTPError, ValueError) as exc:
                last_error = exc
                await asyncio.sleep(0.5 * (2 ** attempt))
        raise RuntimeError(f"GET failed: {url}: {last_error}")

    async def marketplace(self, client: httpx.AsyncClient) -> dict[str, Any]:
        return await self._get_json(
            client, f"{PUBLIC_BASE}/api/frontend/v1/apps/marketplace/marketplace"
        )

    async def models(self, client: httpx.AsyncClient) -> list[dict[str, Any]]:
        payload = await self._get_json(client, f"{PUBLIC_BASE}/api/frontend/v1/catalog/models")
        return payload.get("data") or []

    async def top_apps_for_model(
        self, client: httpx.AsyncClient, permaslug: str,
    ) -> dict[str, Any]:
        return await self._get_json(
            client,
            f"{PUBLIC_BASE}/api/frontend/v1/stats/top-apps-for-model",
            params={"permaslug": permaslug},
        )

    async def official_rankings(
        self, client: httpx.AsyncClient, start_date: str, end_date: str,
        sort: str = "trending", offset: int = 0,
    ) -> dict[str, Any]:
        return await self._get_json(
            client,
            f"{API_BASE}/datasets/app-rankings",
            params={
                "sort": sort, "start_date": start_date, "end_date": end_date,
                "limit": 100, "offset": offset,
            },
            authenticated=True,
        )


class Scanner:
    def __init__(self, settings: Settings, db: Database):
        self.settings = settings
        self.db = db
        self.api = OpenRouterClient(settings)

    async def scan(
        self, scan_models: bool = True, model_limit: int = 0,
        model_offset: int = 0, official_dates: tuple[str, str] | None = None,
    ) -> ScanReport:
        started = datetime.now(timezone.utc).isoformat()
        report = ScanReport(started_at=started)
        timeout = httpx.Timeout(30.0, connect=15.0)
        limits = httpx.Limits(max_connections=max(10, self.settings.model_concurrency + 2))
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True, limits=limits) as client:
            try:
                payload = await self.api.marketplace(client)
                self._store_marketplace(payload, started, report)
            except Exception as exc:  # keep model scan useful if homepage endpoint changes
                report.errors.append(f"marketplace: {exc}")

            if official_dates and self.settings.openrouter_api_key:
                for sort in ("popular", "trending"):
                    for offset in (0, 100):
                        try:
                            payload = await self.api.official_rankings(
                                client, official_dates[0], official_dates[1], sort, offset
                            )
                            self._store_items(
                                payload.get("data") or [], f"official:{sort}",
                                f"{official_dates[0]}:{official_dates[1]}", started, report,
                            )
                        except Exception as exc:
                            report.errors.append(f"official:{sort}:{offset}: {exc}")

            if scan_models:
                try:
                    models = await self.api.models(client)
                    models = models[model_offset:]
                    if model_limit > 0:
                        models = models[:model_limit]
                    await self._scan_models(client, models, started, report)
                except Exception as exc:
                    report.errors.append(f"models: {exc}")

        report.finished_at = datetime.now(timezone.utc).isoformat()
        return report

    def _store_marketplace(self, payload: dict[str, Any], seen_at: str, report: ScanReport) -> None:
        data = payload.get("data") or {}
        for period, items in (data.get("globalRankingMap") or {}).items():
            self._store_items(items or [], "marketplace", period, seen_at, report)
        self._store_items(data.get("popular") or [], "marketplace:popular", "all", seen_at, report)
        trending = [row.get("appAnalytics", row) for row in (data.get("trending") or [])]
        self._store_items(trending, "marketplace:trending", "week", seen_at, report)
        for group, items in (data.get("leaderboards") or {}).items():
            self._store_items(items or [], f"category:{group}", "day", seen_at, report)

    def _store_items(
        self, items: list[dict[str, Any]], source: str, period: str,
        seen_at: str, report: ScanReport,
    ) -> None:
        for item in items:
            if not item or not (item.get("app_id") or (item.get("app") or {}).get("id")):
                continue
            if self.db.upsert_service(item, source, seen_at):
                report.new_services += 1
            self.db.add_observation(item, source, period, seen_at)
            report.services_seen += 1

    async def _scan_models(
        self, client: httpx.AsyncClient, models: list[dict[str, Any]],
        seen_at: str, report: ScanReport,
    ) -> None:
        semaphore = asyncio.Semaphore(self.settings.model_concurrency)

        async def scan_one(model: dict[str, Any]) -> None:
            permaslug = model.get("permaslug")
            slug = model.get("slug") or permaslug
            if not permaslug:
                return
            async with semaphore:
                if self.settings.model_request_delay_seconds:
                    await asyncio.sleep(self.settings.model_request_delay_seconds)
                try:
                    payload = await self.api.top_apps_for_model(client, permaslug)
                    top_apps = ((payload.get("data") or {}).get("top_apps") or [])
                    for item in top_apps:
                        is_new = self.db.upsert_service(item, f"model:{slug}", seen_at)
                        if is_new:
                            report.new_services += 1
                        self.db.upsert_model_hit(item, permaslug, slug, seen_at)
                        self.db.add_observation(item, f"model:{slug}", "week", seen_at)
                        report.services_seen += 1
                    report.models_scanned += 1
                except Exception as exc:
                    report.model_errors += 1
                    if len(report.errors) < 30:
                        report.errors.append(f"model:{slug}: {exc}")

        await asyncio.gather(*(scan_one(model) for model in models))

