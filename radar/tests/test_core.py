from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from radar.db import Database
from radar.research import OpenRouterResearcher


class DatabaseTests(unittest.TestCase):
    def test_service_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Database(Path(tmp) / "test.sqlite3")
            db.initialize()
            item = {
                "app_id": 42,
                "rank": 3,
                "total_tokens": "1200",
                "total_requests": 12,
                "app": {
                    "id": 42,
                    "title": "Test App",
                    "origin_url": "https://example.com/",
                    "categories": ["personal-agent"],
                },
            }
            self.assertTrue(db.upsert_service(item, "test", "2026-01-01T00:00:00+00:00"))
            self.assertFalse(db.upsert_service(item, "test", "2026-01-01T00:01:00+00:00"))
            db.add_observation(item, "test", "day", "2026-01-01T00:00:00+00:00")
            service = db.get_service(42)
            self.assertEqual(service["title"], "Test App")
            self.assertEqual(service["categories"], ["personal-agent"])
            self.assertEqual(len(service["observations"]), 1)


class JsonExtractionTests(unittest.TestCase):
    def test_fenced_json(self):
        value = OpenRouterResearcher._extract_json('```json\n{"main_feature":"x"}\n```')
        self.assertEqual(value["main_feature"], "x")

    def test_json_surrounded_by_text(self):
        value = OpenRouterResearcher._extract_json('answer: {"confidence":80} done')
        self.assertEqual(value["confidence"], 80)


if __name__ == "__main__":
    unittest.main()

