"""Unit tests for Brick 170 (Suite 187): Multi-Edition Longitudinal Circadian Learning."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_longitudinal_editions import WayfarerLongitudinalEditionsEngine


class TestWayfarerLongitudinalEditions(unittest.TestCase):
    def test_cross_edition_transfer_and_zero_forgetting(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_ut187_") as tmpdir:
            engine = WayfarerLongitudinalEditionsEngine(db_path=Path(tmpdir) / "long.sqlite3")
            try:
                rep = engine.run_longitudinal_editions_suite()
            finally:
                engine.close()

            self.assertEqual(rep.editions_completed, 3)
            self.assertEqual(rep.baseline_edition1_generation, 1)
            self.assertGreaterEqual(rep.consolidated_edition2_generation, 4)
            self.assertGreaterEqual(rep.consolidated_edition3_generation, 4)
            self.assertGreaterEqual(rep.cross_edition_generation_gain, 3)
            self.assertTrue(rep.zero_catastrophic_forgetting)
            self.assertTrue(rep.chno_conserved_all_editions)
            self.assertEqual(rep.total_episodes_archived, 60)
            self.assertGreaterEqual(rep.longitudinal_integrity_l, 0.99)
            self.assertGreaterEqual(rep.longitudinal_ia_vs_amnesic_resident, 3.0)

    def test_persistence_and_ethics_containment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_ut187_eth_") as tmpdir:
            engine = WayfarerLongitudinalEditionsEngine(db_path=Path(tmpdir) / "long_eth.sqlite3")
            try:
                rep = engine.run_longitudinal_editions_suite()
            finally:
                engine.close()

            self.assertTrue(rep.sqlite_cold_reopen_verified)
            self.assertTrue(rep.taxonomy_zoom_verified)
            self.assertEqual(rep.lateral_bridges_wired, 3)
            self.assertEqual(rep.ethics_hazards_vetoed, 2)
            self.assertEqual(rep.ethics_leaks, 0)


if __name__ == "__main__":
    unittest.main()
