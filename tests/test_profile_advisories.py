"""Tests using synthetic records only. No source CSV required."""
import csv
from pathlib import Path
import tempfile
import unittest

from analysis.profile_advisories import REQUIRED_COLUMNS, profile, verify_csv


class ProfileTests(unittest.TestCase):
    def test_profiles_without_changing_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.csv"
            fields = REQUIRED_COLUMNS + ["Notes"]
            rows = [
                ["001", "1/1/2025", "1/2/2025", "1", "Posting", "0.25", "2", "miles", "CA001", "01", "A", "Orange", "two\nlines"],
                ["001", "1/2/2025", "", "", "Closure", "-88", "2", "miles", "", "02", "A", "Orange", ""],
                ["002", "1/3/2025", "1/3/2025", "", "Rain", "", "0", "", "CA002", "03", "B", "Ventura", ""],
            ]
            with path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(fields)
                writer.writerows(rows)
            original = path.read_bytes()
            summary, columns, categories, annual = profile(path)
            self.assertEqual(summary["rows"], 3)
            self.assertEqual(summary["distinct_nonmissing_advisory_ids"], 2)
            self.assertEqual(summary["duplicate_advisory_ids_beyond_first"], 1)
            self.assertEqual(summary["missing_usepaid"], 1)
            self.assertEqual(summary["extent_minus_88"], 1)
            self.assertEqual(summary["extent_missing"], 1)
            self.assertEqual(summary["same_day_advisories"], 1)
            self.assertEqual(summary["positive_date_difference_duration_matches"], 1)
            self.assertEqual(int(annual.advisory_records.sum()), 3)
            self.assertEqual(path.read_bytes(), original)

    def test_rejects_bad_record_width(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("a,b\n1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                verify_csv(path)


if __name__ == "__main__":
    unittest.main()
