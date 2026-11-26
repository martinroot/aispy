from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    project_root: Path
    database_path: Path
    openrouter_api_key: str
    research_model: str
    web_search_engine: str
    web_search_max_results: int
    scan_interval_seconds: int
    model_concurrency: int
    model_request_delay_seconds: float
    site_timeout_seconds: float
    user_agent: str
    app_url: str
    app_title: str


def load_settings() -> Settings:
    project_root = Path(__file__).resolve().parent.parent
    load_dotenv(project_root / ".env")
    raw_db_path = Path(os.getenv("DATABASE_PATH", "data/radar.sqlite3"))
    database_path = raw_db_path if raw_db_path.is_absolute() else project_root / raw_db_path
    database_path.parent.mkdir(parents=True, exist_ok=True)
    return Settings(
        project_root=project_root,
        database_path=database_path,
        openrouter_api_key=os.getenv("OPENROUTER_API_KEY", "").strip(),
        research_model=os.getenv("RESEARCH_MODEL", "deepseek/deepseek-v4-flash-0731").strip(),
        web_search_engine=os.getenv("WEB_SEARCH_ENGINE", "auto").strip(),
        web_search_max_results=max(1, min(10, int(os.getenv("WEB_SEARCH_MAX_RESULTS", "5")))),
        scan_interval_seconds=max(60, int(os.getenv("SCAN_INTERVAL_SECONDS", "1800"))),
        model_concurrency=max(1, min(20, int(os.getenv("MODEL_CONCURRENCY", "5")))),
        model_request_delay_seconds=max(0.0, float(os.getenv("MODEL_REQUEST_DELAY_SECONDS", "0.10"))),
        site_timeout_seconds=max(3.0, float(os.getenv("SITE_TIMEOUT_SECONDS", "15"))),
        user_agent=os.getenv("USER_AGENT", "OpenRouterServiceRadar/1.0 (+local research tool)"),
        app_url=os.getenv("APP_URL", "http://localhost:8787"),
        app_title=os.getenv("APP_TITLE", "OpenRouter Service Radar"),
    )
