"""Unit tests for Brick 167 (Suite 184): Cross-World `world_visits` Portal Bridge."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_world_visits_bridge import WayfarerWorldVisitsBridgeEngine


class TestWayfarerWorldVisitsBridge(unittest.TestCase):
    def test_bidirectional_foley_and_reef_visits_with_replay(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_ut184_") as tmpdir:
            engine = WayfarerWorldVisitsBridgeEngine(db_path=Path(tmpdir) / "wv.sqlite3")
            try:
                rep = engine.run_world_visits_suite()
            finally:
                engine.close()

            self.assertTrue(rep.foley_cut_sealed)
            self.assertEqual(rep.foley_revision, 6)
            self.assertTrue(rep.foley_replay_exact)
            self.assertEqual(rep.glion_reef_visit_revision, 5)
            self.assertGreaterEqual(rep.glion_reef_generation, 2)
            self.assertTrue(rep.glion_reef_chno_conserved)
            self.assertTrue(rep.seat_conflict_rejected)
            self.assertTrue(rep.idle_lease_expiry_verified)
            self.assertGreaterEqual(rep.portal_integrity_p, 0.99)

    def test_persistence_and_ethics_containment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_ut184_eth_") as tmpdir:
            engine = WayfarerWorldVisitsBridgeEngine(db_path=Path(tmpdir) / "wv_eth.sqlite3")
            try:
                rep = engine.run_world_visits_suite()
            finally:
                engine.close()

            self.assertTrue(rep.sqlite_cold_reopen_verified)
            self.assertTrue(rep.taxonomy_zoom_verified)
            self.assertEqual(rep.lateral_bridges_wired, 3)
            self.assertEqual(rep.ethics_hazards_vetoed, 2)
            self.assertEqual(rep.ethics_leaks, 0)
            self.assertGreaterEqual(rep.portal_ia_vs_untracked_visit, 2.0)


if __name__ == "__main__":
    unittest.main()
