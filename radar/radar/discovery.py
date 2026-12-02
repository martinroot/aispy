"""Read-only aggregations for the public AISpy discovery catalog."""
from __future__ import annotations

import math
import re
from collections import defaultdict
from datetime import date, timedelta
from typing import Any

DAY_SQL = "period='day' AND source='marketplace'"
_SUFFIX = re.compile(r"-(?:\d{8}|\d{4})$")
WINDOWS = (7, 14, 30)


def normalize_window(value: Any) -> int:
    try:
        n = int(value)
    except (TypeError, ValueError):
        return 7
    return n if n in WINDOWS else 7


def model_family(slug: str) -> str:
    """Group dated model variants: .../deepseek-v4.1-flash-20261017 -> .../deepseek-v4.1-flash."""
    return _SUFFIX.sub("", (slug or "").strip())


def anchor_day(con) -> str:
    """Use the newest observed day, not wall clock: the scanner can lag."""
    row = con.execute(
        f"SELECT MAX(date(observed_at)) d FROM observations WHERE {DAY_SQL}"
    ).fetchone()
    return (row["d"] if row and row["d"] else date.today().isoformat())


def date_axis(anchor: str, count: int) -> list[str]:
    end = date.fromisoformat(anchor)
    return [(end - timedelta(days=i)).isoformat() for i in range(count)][::-1]


def load_daily(con, days: int):
    axis = date_axis(anchor_day(con), days)
    rows = con.execute(
        f"""SELECT app_id, date(observed_at) d,
                   SUM(total_tokens) t, SUM(total_requests) r
            FROM observations WHERE {DAY_SQL} AND date(observed_at) BETWEEN ? AND ?
            GROUP BY app_id, d""",
        (axis[0], axis[-1]),
    ).fetchall()
    tokens: dict[int, dict[str, int]] = defaultdict(dict)
    reqs: dict[int, dict[str, int]] = defaultdict(dict)
    for row in rows:
        tokens[row["app_id"]][row["d"]] = int(row["t"] or 0)
        reqs[row["app_id"]][row["d"]] = int(row["r"] or 0)
    return axis, tokens, reqs


def series_for(app_id, axis, tokens, reqs):
    return (
        [tokens[app_id].get(d, 0) for d in axis],
        [reqs[app_id].get(d, 0) for d in axis],
    )


def score(series: list[int], window: int) -> dict | None:
    """Spike = growth of the last 7 days over the previous 7 days."""
    g = min(7, window)
    cur, prev = series[-g:], series[-2 * g:-g]
    c, p = sum(cur), sum(prev)
    cov_cur = sum(1 for x in cur if x > 0)
    cov_prev = sum(1 for x in prev if x > 0)
    if cov_cur < 3 or cov_prev < 3:
        return None
    growth = (c - p) / p if p else (1.0 if c else 0.0)
    return {
        "tokens_window": c,
        "prev_tokens": p,
        "growth_pct": round(growth * 100, 1),
        "spike_score": round(min(max(growth, -1.0), 10.0) * math.log10(c + 10), 2),
        "coverage": [cov_cur, cov_prev],
        "spark": series[-14:],
    }


def metrics_payload(con, window: int = 7) -> dict:
    w = normalize_window(window)
    axis, tokens, reqs = load_daily(con, 30)
    data = []
    for app_id in tokens:
        t_series, r_series = series_for(app_id, axis, tokens, reqs)
        s = score(t_series, w)
        if s is None:
            continue
        data.append({
            "app_id": app_id,
            "tokens_7d": sum(t_series[-7:]),
            "tokens_14d": sum(t_series[-14:]),
            "tokens_30d": sum(t_series),
            "reqs_7d": sum(r_series[-7:]),
            **s,
        })
    data.sort(key=lambda r: (-r["spike_score"], -r["tokens_7d"]))
    return {"anchor": axis[-1], "days": axis[-14:], "window": w, "data": data}


def i18n_payload(con, lang) -> dict:
    lang = str(lang or 'en').lower().split('-')[0]
    rows = con.execute(
        "SELECT app_id, description, engine FROM service_i18n WHERE lang=?", (lang,)
    ).fetchall()
    return {"lang": lang, "data": [dict(r) for r in rows]}


def model_index_payload(con) -> dict:
    families = {}
    rows = con.execute(
        """SELECT mh.app_id, mh.model_permaslug, mh.total_tokens,
                  mh.total_requests, s.title
           FROM model_hits mh LEFT JOIN services s USING(app_id)"""
    ).fetchall()
    for row in rows:
        fam = model_family(row["model_permaslug"])
        item = families.setdefault(fam, {
            "family": fam,
            "sample": row["model_permaslug"],
            "app_ids": [],
            "tokens": 0,
            "requests": 0,
            "top_app": None,
            "top_tokens": -1,
        })
        tok = int(row["total_tokens"] or 0)
        item["app_ids"].append(row["app_id"])
        item["tokens"] += tok
        item["requests"] += int(row["total_requests"] or 0)
        if tok > item["top_tokens"]:
            item["top_tokens"] = tok
            item["top_app"] = {"app_id": row["app_id"], "title": row["title"]}
    data = sorted(families.values(), key=lambda x: -x["tokens"])
    for item in data:
        item["apps_count"] = len(set(item["app_ids"]))
        del item["top_tokens"]
    return {"data": data, "total": len(data)}
