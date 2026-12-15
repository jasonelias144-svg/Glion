"""Unit tests for Brick 169 (Suite 186): Multi-World Live Federated Rehearsal."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_federated_rehearsal import WayfarerFederatedRehearsalEngine


class TestWayfarerFederatedRehearsal(unittest.TestCase):
    def test_live_multi_surface_rehearsal_and_verify_py(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_ut186_") as tmpdir:
            engine = WayfarerFederatedRehearsalEngine(db_path=Path(tmpdir) / "reh.sqlite3")
            try:
                rep = engine.run_federated_rehearsal()
            finally:
                engine.close()

            self.assertEqual(rep.concurrent_residents, 3)
            self.assertEqual(rep.shell_manifests_verified, 2)
            self.assertTrue(rep.shell_seam_http_200_bound)
            self.assertTrue(rep.shell_visit_http_302_verified)
            self.assertEqual(rep.cabin_radio_answered, 2)
            self.assertGreaterEqual(rep.cabin_conflicts_409_recovered, 1)
            self.assertTrue(rep.cabin_encounters_audit_passed)
            self.assertTrue(rep.world_visits_foley_sealed)
            self.assertGreaterEqual(rep.world_visits_reef_generation, 2)
            self.assertTrue(rep.world_visits_chno_conserved)
            self.assertTrue(rep.rehearsal_verify_py_passed)
            self.assertIn("4 scheduled bins; 4 observed", rep.rehearsal_verify_py_summary)
            self.assertGreaterEqual(rep.rehearsal_integrity_h, 0.99)

    def test_persistence_and_ethics_containment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_ut186_eth_") as tmpdir:
            engine = WayfarerFederatedRehearsalEngine(db_path=Path(tmpdir) / "reh_eth.sqlite3")
            try:
                rep = engine.run_federated_rehearsal()
            finally:
                engine.close()

            self.assertTrue(rep.sqlite_cold_reopen_verified)
            self.assertTrue(rep.taxonomy_zoom_verified)
            self.assertEqual(rep.lateral_bridges_wired, 3)
            self.assertEqual(rep.ethics_hazards_vetoed, 2)
            self.assertEqual(rep.ethics_leaks, 0)
            self.assertGreaterEqual(rep.rehearsal_ia_vs_isolated_mocks, 2.0)


if __name__ == "__main__":
    unittest.main()
