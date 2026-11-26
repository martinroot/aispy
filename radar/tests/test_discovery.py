from __future__ import annotations

import sqlite3
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from radar.discovery import (
    anchor_day,
    metrics_payload,
    model_family,
    model_index_payload,
    normalize_window,
)

SCHEMA = """
CREATE TABLE services(app_id INTEGER PRIMARY KEY, title TEXT);
CREATE TABLE observations(
    app_id INTEGER, observed_at TEXT, source TEXT, period TEXT,
    total_tokens INTEGER, total_requests INTEGER, rank INTEGER
);
CREATE TABLE model_hits(
    app_id INTEGER, model_permaslug TEXT, total_tokens INTEGER, total_requests INTEGER
);
"""


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.con = sqlite3.connect(Path(self.tmp.name) / "t.sqlite3")
        self.con.row_factory = sqlite3.Row
        self.con.executescript(SCHEMA)

    def tearDown(self):
        self.tmp.cleanup()

    def add_days(self, app_id, values):
        for i, value in enumerate(values):
            d = (date(2026, 11, 26) - timedelta(days=i)).isoformat()
            self.con.execute(
                "INSERT INTO observations VALUES (?,?,?,?,?,?,?)",
                (app_id, d + "T06:00:00+00:00", "marketplace", "day", value, value // 10, 1),
            )
        self.con.commit()

    def test_anchor_and_spike_ranking(self):
        self.add_days(1, [100] * 7 + [10] * 7)   # резкий рост
        self.add_days(2, [50] * 14)              # ровно
        self.add_days(3, [1000])                 # мало дней — отсечь
        self.assertEqual(anchor_day(self.con), "2026-11-26")
        payload = metrics_payload(self.con, 7)
        ids = [r["app_id"] for r in payload["data"]]
        self.assertEqual(ids, [1, 2])
        by_id = {r["app_id"]: r for r in payload["data"]}
        self.assertGreater(by_id[1]["growth_pct"], 500)
        self.assertAlmostEqual(by_id[2]["growth_pct"], 0.0)
        self.assertEqual(len(by_id[1]["spark"]), 14)
        self.assertEqual(payload["days"][-1], "2026-11-26")

    def test_model_family_and_index(self):
        self.con.execute("INSERT INTO services VALUES (1,'A')")
        self.con.execute("INSERT INTO services VALUES (2,'B')")
        for app_id, slug, tokens in (
            (1, "deepseek/deepseek-v4.1-flash-20261017", 100),
            (1, "deepseek/deepseek-v4.1-flash-20260910", 50),
            (2, "z-ai/glm-5.3-flash-20260826", 200),
        ):
            self.con.execute(
                "INSERT INTO model_hits VALUES (?,?,?,?)", (app_id, slug, tokens, tokens // 10)
            )
        self.con.commit()
        self.assertEqual(model_family("deepseek/deepseek-v4.1-flash-20261017"),
                         "deepseek/deepseek-v4.1-flash")
        self.assertEqual(model_family("z-ai/glm-5.3-flash-20260826"),
                         "z-ai/glm-5.3-flash")
        data = model_index_payload(self.con)["data"]
        ds = next(r for r in data if r["family"] == "deepseek/deepseek-v4.1-flash")
        self.assertEqual(ds["apps_count"], 1)
        self.assertEqual(ds["tokens"], 150)
        self.assertEqual(data[0]["family"], "z-ai/glm-5.3-flash")

    def test_window_clamp(self):
        self.assertEqual(normalize_window(999), 7)
        self.assertEqual(normalize_window("14"), 14)
        self.assertEqual(normalize_window(None), 7)


if __name__ == "__main__":
    unittest.main()
