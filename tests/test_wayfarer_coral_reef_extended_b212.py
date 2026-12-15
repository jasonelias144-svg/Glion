"""Unit tests for Brick 212 (Suite 229): Reef Knowledge Dividend & Resumable Wayfarer Coral Reef Harness."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_coral_reef_extended_b212 import (
    EpistemicCoralDividendEngine,
    WayfarerCoralReefExtendedHarness,
    validate_coral_reef_templates_patch_live,
)


class TestWayfarerCoralReefExtendedB212(unittest.TestCase):
    def test_dividend_triple_win_and_patch(self) -> None:
        self.assertTrue(validate_coral_reef_templates_patch_live())
        div = EpistemicCoralDividendEngine.run_dividend_comparison(seeds=(7, 42), ticks=60)
        self.assertTrue(div.all_outer_glion)
        self.assertTrue(div.all_hot_caches_bounded_16)
        self.assertGreater(div.rl_mean_reef_facts, div.ctrl_mean_reef_facts)
        self.assertGreater(div.rl_mean_bits, div.ctrl_mean_bits)
        self.assertGreater(div.rl_mean_reward, div.ctrl_mean_reward)

    def test_extended_resume_bit_identical(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ledgers = Path(td) / "ledgers"
            r1, rows = WayfarerCoralReefExtendedHarness.run_extended("short", seeds=(7,), work_dir=ledgers)
            r2, _ = WayfarerCoralReefExtendedHarness.run_extended("short", seeds=(7,), work_dir=ledgers)
            self.assertEqual(r1.report_sha256, r2.report_sha256)
            self.assertTrue(r1.cold_replay_verified)
            self.assertTrue(r1.templates_patch_verified)
            files = WayfarerCoralReefExtendedHarness.export_observed_edition_archive(Path(td) / "arch", r1, rows)
            self.assertTrue(Path(files["summary_json"]).exists())


if __name__ == "__main__":
    unittest.main()
