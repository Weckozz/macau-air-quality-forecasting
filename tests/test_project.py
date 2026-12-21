"""Checks that need only the Python standard library and files in this repository."""

import csv
import tempfile
import unittest
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from scripts.evaluate import ARCHIVE, ROOT, WEEK, load, metrics, series


class DataTests(unittest.TestCase):
    def test_training_dates(self):
        expected = {date(2023, 12, 6) + timedelta(days=i) for i in range(1000)}
        self.assertEqual(max(expected) + timedelta(days=1), WEEK[0])
        for name, columns in (
            ("macau_air_quality_daily.csv", ("pm10", "o3")),
            ("macau_air_quality_pm25.CSV", ("pm2.5",)),
        ):
            with (ROOT / "data" / name).open(encoding="utf-8-sig", newline="") as f:
                next(f)  # exporter label
                rows = list(csv.DictReader(f))
            days = [date.fromisoformat(row["date"].replace("/", "-")) for row in rows]
            self.assertEqual(len(days), len(expected))
            self.assertEqual(set(days), expected)
            for col in columns:
                missing = [day for day, row in zip(days, rows) if row[col] == "--"]
                self.assertEqual(missing, [date(2025, 3, 12)] if col == "pm2.5" else [])
                self.assertTrue(all(Decimal(row[col]) >= 0 for row in rows if row[col] != "--"))

    def test_rainfall(self):
        with (ROOT / "data" / "rainfall.csv").open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        dates = [date.fromisoformat(row["date"]) for row in rows]
        self.assertEqual(dates, [date(2023, 12, 6) + timedelta(days=i) for i in range(1000)])
        amounts = [Decimal(row["precipitation_mm"]) for row in rows]
        self.assertTrue(all(x.is_finite() and x >= 0 for x in amounts))
        self.assertEqual(sum(amounts), Decimal("6179.0"))
        self.assertEqual(amounts.count(0), 611)
        self.assertEqual(max(amounts), Decimal("265.4"))
        self.assertEqual(dates[amounts.index(max(amounts))], date(2025, 8, 14))


class EvaluationTests(unittest.TestCase):
    def test_archived_scores(self):
        expected = {
            "pm10": (6.06, 7.18, 31.01),
            "pm25": (4.95, 5.78, 58.82),
            "o3": (23.56, 28.88, 37.73),
        }
        for key, pair in load(ARCHIVE).items():
            self.assertEqual(tuple(round(x, 2) for x in metrics(*pair)), expected[key])

    def test_december_refit_scores(self):
        expected = {
            "pm10": (6.06, 7.18, 31.00),
            "pm25": (4.57, 5.84, 40.87),
            "o3": (23.56, 28.88, 37.73),
        }
        pairs = load(ROOT / "results" / "december-2026")
        self.assertEqual(set(pairs), set(expected))
        for key, pair in pairs.items():
            self.assertEqual(tuple(round(x, 2) for x in metrics(*pair)), expected[key])

    def test_zero_observation(self):
        self.assertEqual(metrics([0, 3], [1, 2]), (1, 1, None))

    def test_duplicate_and_missing_dates_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "series.csv"
            for days in (WEEK[:-1], WEEK[:-1] + (WEEK[0],)):
                path.write_text("date,x\n" + "".join(f"{day},2\n" for day in days), encoding="utf-8")
                with self.assertRaises(ValueError):
                    series(path, "x")


if __name__ == "__main__":
    unittest.main()
