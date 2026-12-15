"""Unit tests for Brick 204 (Suite 221): Wayfarer Composed Extended Harness."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_basenet_benchmark_engine import WayfarerBaseNetBenchmarkEngine
from sim_env.wayfarer_composed_extended_b204 import WayfarerComposedExtendedEngine


class TestWayfarerComposedExtendedB204(unittest.TestCase):
    def test_composed_short_and_bit_identical_resume(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledgers = Path(td) / "ledgers"
            rep1, rows1 = WayfarerComposedExtendedEngine.run_composed_extended(
                profile="short", seeds=(7,), work_dir=ledgers
            )
            rep2, _ = WayfarerComposedExtendedEngine.run_composed_extended(
                profile="short", seeds=(7,), work_dir=ledgers
            )
            self.assertTrue(rep1.conservation_verified)
            self.assertTrue(rep1.cold_replay_verified)
            self.assertTrue(rep1.zero_safety_leaks)
            self.assertEqual(len(rep1.contenders), 5)
            self.assertEqual(rep1.report_sha256, rep2.report_sha256)
            files = WayfarerBaseNetBenchmarkEngine.export_observed_edition_archive(Path(td) / "arch", rep1, rows1)
            self.assertTrue(Path(files["summary_json"]).exists())
            self.assertTrue(Path(files["five_minute_bins_csv"]).exists())


if __name__ == "__main__":
    unittest.main()
