import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ReportingWindow(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run(
            [
                sys.executable,
                str(ROOT / "resource_ledger.py"),
                str(ROOT / "examples/synthetic.csv"),
                *args,
            ],
            capture_output=True,
            encoding="utf-8",
            timeout=10,
            check=False,
        )

    def test_missing_months_at_both_ends_are_unknown(self):
        run = self.cli("--period", "2025-12", "2026-03")
        self.assertEqual(run.returncode, 0, run.stderr)
        report = json.loads(run.stdout)
        self.assertEqual(report["months"], ["2025-12", "2026-01", "2026-02", "2026-03"])
        self.assertEqual(len(report["periods"]), 8)
        default = json.loads(self.cli().stdout)
        self.assertEqual(report["periods"][2:-2], default["periods"])
        for index in (0, -1):
            for metric in report["monthly_recorded_totals"][index]["metrics"].values():
                self.assertIsNone(metric["recorded_total"])
                self.assertEqual(metric["reporting_sites"], 0)
                self.assertEqual(metric["missing_sites"], report["known_sites"])

    def test_markdown_names_the_requested_window(self):
        run = self.cli("--period", "2026-01", "2026-03", "--format", "markdown")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("2026-01 through 2026-03", run.stdout)
        self.assertIn("| 2026-03 | water | — | m3 | 0 |", run.stdout)

    def test_invalid_windows_preserve_existing_output(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "report"
            output.write_text("keep")
            for start, end in [
                ("2026-02", "2026-04"),
                ("2025-01", "2026-01"),
                ("2026-03", "2026-01"),
                ("0000-01", "2026-03"),
                ("2026-1", "2026-12"),
                ("2025-12", "2026-13"),
                ("1900-01", "2026-12"),
            ]:
                with self.subTest(start=start, end=end):
                    run = self.cli("--period", start, end, "--output", str(output))
                    self.assertEqual(run.returncode, 2)
                    self.assertIn("validation error", run.stderr)
                    self.assertEqual(output.read_text(), "keep")
