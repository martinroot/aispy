from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Database:
    def __init__(self, path: Path):
        self.path = path

    @contextmanager
    def connect(self):
        con = sqlite3.connect(self.path, timeout=30)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA foreign_keys=ON")
        try:
            yield con
            con.commit()
        finally:
            con.close()

    def initialize(self) -> None:
        with self.connect() as con:
            con.executescript(
                """
                CREATE TABLE IF NOT EXISTS services (
                    app_id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    slug TEXT,
                    description TEXT,
                    main_url TEXT,
                    origin_url TEXT,
                    source_code_url TEXT,
                    favicon_url TEXT,
                    categories_json TEXT NOT NULL DEFAULT '[]',
                    openrouter_created_at TEXT,
                    first_seen_at TEXT NOT NULL,
                    last_seen_at TEXT NOT NULL,
                    first_source TEXT,
                    last_source TEXT,
                    is_new INTEGER NOT NULL DEFAULT 1
                );

                CREATE TABLE IF NOT EXISTS observations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    app_id INTEGER NOT NULL,
                    observed_at TEXT NOT NULL,
                    source TEXT NOT NULL,
                    period TEXT,
                    rank INTEGER,
                    total_tokens INTEGER NOT NULL DEFAULT 0,
                    total_requests INTEGER NOT NULL DEFAULT 0,
                    UNIQUE(app_id, observed_at, source, period),
                    FOREIGN KEY(app_id) REFERENCES services(app_id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS model_hits (
                    app_id INTEGER NOT NULL,
                    model_permaslug TEXT NOT NULL,
                    model_slug TEXT,
                    rank INTEGER,
                    total_tokens INTEGER NOT NULL DEFAULT 0,
                    total_requests INTEGER NOT NULL DEFAULT 0,
                    first_seen_at TEXT NOT NULL,
                    last_seen_at TEXT NOT NULL,
                    PRIMARY KEY(app_id, model_permaslug),
                    FOREIGN KEY(app_id) REFERENCES services(app_id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS research (
                    app_id INTEGER PRIMARY KEY,
                    researched_at TEXT NOT NULL,
                    model TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    status TEXT NOT NULL,
                    site_title TEXT,
                    site_description TEXT,
                    main_feature TEXT,
                    core_idea TEXT,
                    target_audience TEXT,
                    monetization TEXT,
                    replicability TEXT,
                    confidence INTEGER,
                    summary TEXT,
                    sources_json TEXT NOT NULL DEFAULT '[]',
                    raw_json TEXT,
                    error TEXT,
                    is_best INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY(app_id) REFERENCES services(app_id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_services_first_seen ON services(first_seen_at DESC);
                CREATE INDEX IF NOT EXISTS idx_observations_app_time ON observations(app_id, observed_at DESC);
                CREATE INDEX IF NOT EXISTS idx_model_hits_last_seen ON model_hits(last_seen_at DESC);
                """
            )
            service_cols = {row[1] for row in con.execute("PRAGMA table_info(services)").fetchall()}
            if "user_good" not in service_cols:
                con.execute("ALTER TABLE services ADD COLUMN user_good INTEGER NOT NULL DEFAULT 0")
            if "user_tag" not in service_cols:
                con.execute("ALTER TABLE services ADD COLUMN user_tag TEXT NOT NULL DEFAULT ''")
            cols = {row[1] for row in con.execute("PRAGMA table_info(research)").fetchall()}
            if "is_best" not in cols:
                con.execute("ALTER TABLE research ADD COLUMN is_best INTEGER NOT NULL DEFAULT 0")
            if "aistar" not in cols:
                con.execute("ALTER TABLE research ADD COLUMN aistar INTEGER")

    def upsert_service(self, item: dict[str, Any], source: str, seen_at: str) -> bool:
        app = item.get("app") or {}
        app_id = int(item.get("app_id") or app.get("id"))
        with self.connect() as con:
            existed = con.execute("SELECT 1 FROM services WHERE app_id=?", (app_id,)).fetchone() is not None
            con.execute(
                """
                INSERT INTO services (
                    app_id, title, slug, description, main_url, origin_url,
                    source_code_url, favicon_url, categories_json,
                    openrouter_created_at, first_seen_at, last_seen_at,
                    first_source, last_source, is_new
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                ON CONFLICT(app_id) DO UPDATE SET
                    title=COALESCE(NULLIF(excluded.title, ''), services.title),
                    slug=COALESCE(excluded.slug, services.slug),
                    description=COALESCE(excluded.description, services.description),
                    main_url=COALESCE(excluded.main_url, services.main_url),
                    origin_url=COALESCE(excluded.origin_url, services.origin_url),
                    source_code_url=COALESCE(excluded.source_code_url, services.source_code_url),
                    favicon_url=COALESCE(excluded.favicon_url, services.favicon_url),
                    categories_json=CASE WHEN excluded.categories_json != '[]'
                        THEN excluded.categories_json ELSE services.categories_json END,
                    openrouter_created_at=COALESCE(excluded.openrouter_created_at, services.openrouter_created_at),
                    last_seen_at=excluded.last_seen_at,
                    last_source=excluded.last_source
                """,
                (
                    app_id,
                    app.get("title") or item.get("app_name") or f"App {app_id}",
                    app.get("slug"), app.get("description"), app.get("main_url"),
                    app.get("origin_url"), app.get("source_code_url"), app.get("favicon_url"),
                    json.dumps(app.get("categories") or [], ensure_ascii=False),
                    app.get("created_at"), seen_at, seen_at, source, source,
                ),
            )
        return not existed

    def add_observation(self, item: dict[str, Any], source: str, period: str | None, seen_at: str) -> None:
        app = item.get("app") or {}
        app_id = int(item.get("app_id") or app.get("id"))
        with self.connect() as con:
            con.execute(
                """
                INSERT OR IGNORE INTO observations
                    (app_id, observed_at, source, period, rank, total_tokens, total_requests)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    app_id, seen_at, source, period, item.get("rank"),
                    int(item.get("total_tokens") or 0), int(item.get("total_requests") or 0),
                ),
            )

    def upsert_model_hit(self, item: dict[str, Any], model_permaslug: str, model_slug: str, seen_at: str) -> None:
        app = item.get("app") or {}
        app_id = int(item.get("app_id") or app.get("id"))
        with self.connect() as con:
            con.execute(
                """
                INSERT INTO model_hits
                    (app_id, model_permaslug, model_slug, rank, total_tokens,
                     total_requests, first_seen_at, last_seen_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(app_id, model_permaslug) DO UPDATE SET
                    rank=excluded.rank,
                    total_tokens=excluded.total_tokens,
                    total_requests=excluded.total_requests,
                    last_seen_at=excluded.last_seen_at
                """,
                (
                    app_id, model_permaslug, model_slug, item.get("rank"),
                    int(item.get("total_tokens") or 0), int(item.get("total_requests") or 0),
                    seen_at, seen_at,
                ),
            )

    def save_research(self, app_id: int, model: str, mode: str, data: dict[str, Any], raw: str) -> None:
        sources = data.get("sources") if isinstance(data.get("sources"), list) else []
        with self.connect() as con:
            con.execute(
                """
                INSERT INTO research (
                    app_id, researched_at, model, mode, status, site_title,
                    site_description, main_feature, core_idea, target_audience,
                    monetization, replicability, confidence, summary,
                    sources_json, raw_json, error
                ) VALUES (?, ?, ?, ?, 'ok', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)
                ON CONFLICT(app_id) DO UPDATE SET
                    researched_at=excluded.researched_at, model=excluded.model,
                    mode=excluded.mode, status='ok', site_title=excluded.site_title,
                    site_description=excluded.site_description, main_feature=excluded.main_feature,
                    core_idea=excluded.core_idea, target_audience=excluded.target_audience,
                    monetization=excluded.monetization, replicability=excluded.replicability,
                    confidence=excluded.confidence, summary=excluded.summary,
                    sources_json=excluded.sources_json, raw_json=excluded.raw_json, error=NULL
                """,
                (
                    app_id, utc_now(), model, mode, data.get("site_title"),
                    data.get("site_description"), data.get("main_feature"), data.get("core_idea"),
                    data.get("target_audience"), data.get("monetization"), data.get("replicability"),
                    data.get("confidence"), data.get("summary"),
                    json.dumps(sources, ensure_ascii=False), raw,
                ),
            )

    def save_research_error(self, app_id: int, model: str, mode: str, error: str) -> None:
        with self.connect() as con:
            con.execute(
                """
                INSERT INTO research (app_id, researched_at, model, mode, status, error)
                VALUES (?, ?, ?, ?, 'error', ?)
                ON CONFLICT(app_id) DO UPDATE SET
                    researched_at=excluded.researched_at, model=excluded.model,
                    mode=excluded.mode, status='error', error=excluded.error
                """,
                (app_id, utc_now(), model, mode, error[:2000]),
            )

    def get_service(self, app_id: int) -> dict[str, Any] | None:
        with self.connect() as con:
            row = con.execute(
                """
                SELECT s.*, r.status AS research_status, r.main_feature, r.core_idea,
                       r.target_audience, r.monetization, r.replicability,
                       r.confidence, r.summary, r.sources_json, r.researched_at, r.error, r.is_best
                FROM services s LEFT JOIN research r USING(app_id)
                WHERE s.app_id=?
                """,
                (app_id,),
            ).fetchone()
            if not row:
                return None
            result = dict(row)
            result["categories"] = json.loads(result.pop("categories_json") or "[]")
            result["sources"] = json.loads(result.pop("sources_json") or "[]") if result.get("sources_json") else []
            result["models"] = [dict(x) for x in con.execute(
                "SELECT * FROM model_hits WHERE app_id=? ORDER BY total_tokens DESC", (app_id,)
            ).fetchall()]
            result["observations"] = [dict(x) for x in con.execute(
                "SELECT * FROM observations WHERE app_id=? ORDER BY observed_at DESC LIMIT 30", (app_id,)
            ).fetchall()]
            return result

    def list_services(
        self, limit: int = 100, offset: int = 0, query: str = "",
        only_new: bool = False, researched: str = "all", best: str = "all",
        good: str = "all", tag: str = "",
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if query:
            clauses.append("(s.title LIKE ? OR s.description LIKE ? OR s.origin_url LIKE ?)")
            needle = f"%{query}%"
            params.extend([needle, needle, needle])
        if only_new:
            clauses.append("s.is_new=1")
        if researched == "yes":
            clauses.append("r.status='ok'")
        elif researched == "no":
            clauses.append("r.app_id IS NULL")
        if best == "yes":
            clauses.append("r.is_best=1")
        elif best == "no":
            clauses.append("COALESCE(r.is_best,0)=0")
        if good == "yes":
            clauses.append("s.user_good=1")
        elif good == "no":
            clauses.append("COALESCE(s.user_good,0)=0")
        if tag.strip():
            clauses.append("LOWER(COALESCE(s.user_tag,'')) LIKE LOWER(?)")
            params.append(f"%{tag.strip()}%")
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"""
            SELECT s.*, r.status AS research_status, r.main_feature, r.core_idea,
                   r.confidence, r.researched_at, r.is_best,
                   COALESCE(MAX(o.total_tokens), 0) AS max_tokens,
                   COALESCE(MAX(o.total_requests), 0) AS max_requests,
                   COUNT(DISTINCT mh.model_permaslug) AS model_count
            FROM services s
            LEFT JOIN research r USING(app_id)
            LEFT JOIN observations o USING(app_id)
            LEFT JOIN model_hits mh USING(app_id)
            {where}
            GROUP BY s.app_id
            ORDER BY COALESCE(MAX(o.total_tokens), 0) DESC, s.first_seen_at DESC
            LIMIT ? OFFSET ?
        """
        params.extend([max(1, min(limit, 1000)), max(0, offset)])
        with self.connect() as con:
            rows = con.execute(sql, params).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["categories"] = json.loads(item.pop("categories_json") or "[]")
            result.append(item)
        return result

    def research_candidates(self, limit: int, only_new: bool, force: bool) -> Iterable[dict[str, Any]]:
        clauses = ["COALESCE(s.main_url, s.origin_url) IS NOT NULL"]
        if only_new:
            clauses.append("s.is_new=1")
        if not force:
            clauses.append("r.app_id IS NULL")
        with self.connect() as con:
            rows = con.execute(
                f"""
                SELECT s.* FROM services s LEFT JOIN research r USING(app_id)
                WHERE {' AND '.join(clauses)}
                ORDER BY s.first_seen_at DESC LIMIT ?
                """,
                (max(1, min(limit, 500)),),
            ).fetchall()
            return [dict(row) for row in rows]

    def update_user_label(self, app_id: int, good: bool, tag: str) -> bool:
        with self.connect() as con:
            cur = con.execute(
                "UPDATE services SET user_good=?, user_tag=? WHERE app_id=?",
                (1 if good else 0, tag.strip()[:120], app_id),
            )
            return cur.rowcount > 0

    def mark_seen(self, app_id: int) -> None:
        with self.connect() as con:
            con.execute("UPDATE services SET is_new=0 WHERE app_id=?", (app_id,))

    def stats(self) -> dict[str, int]:
        with self.connect() as con:
            row = con.execute(
                """
                SELECT COUNT(*) AS services,
                       SUM(CASE WHEN is_new=1 THEN 1 ELSE 0 END) AS new_services,
                       (SELECT COUNT(*) FROM research WHERE status='ok') AS researched,
                       (SELECT COUNT(DISTINCT model_permaslug) FROM model_hits) AS models_scanned
                FROM services
                """
            ).fetchone()
            return {key: int(row[key] or 0) for key in row.keys()}

