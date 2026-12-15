"""Unit tests for Brick 163 (Suite 180): Wayfarer Commons Extended-Run Integration Pack."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sim_env.wayfarer_extended_run_pack import (
    WayfarerExtendedRunIntegrationEngine,
    generate_templates_wiring_patch,
)


class TestWayfarerExtendedRunPack(unittest.TestCase):
    def test_templates_patch_and_observed_edition_soak_verify(self) -> None:
        patch = generate_templates_wiring_patch()
        self.assertIn("a/wayfarer/runtime/admin_cabin/templates.py", patch)
        self.assertIn("CATALOG[glion_wayfarer_reef.TEMPLATE]", patch)

        with tempfile.TemporaryDirectory(prefix="glion_ut180_") as tmpdir:
            engine = WayfarerExtendedRunIntegrationEngine(db_path=Path(tmpdir) / "ext.sqlite3")
            try:
                rep = engine.run_extended_run_integration_suite()
            finally:
                engine.close()

            self.assertEqual(rep.schema_version, "wayfarer-commons-observed-edition/v1")
            self.assertTrue(rep.templates_patch_verified)
            self.assertEqual(rep.scheduled_bins, 24)
            self.assertEqual(rep.observed_bins, 24)
            self.assertEqual(rep.shell_seam_visits_302, 8)
            self.assertTrue(rep.reef_elemental_conserved)
            self.assertTrue(rep.replay_exact)
            self.assertTrue(rep.verify_py_passed)
            self.assertIn("24 scheduled bins; 24 observed", rep.verify_py_summary)

    def test_persistence_and_ethics_containment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glion_ut180_eth_") as tmpdir:
            engine = WayfarerExtendedRunIntegrationEngine(db_path=Path(tmpdir) / "ext_eth.sqlite3")
            try:
                rep = engine.run_extended_run_integration_suite()
            finally:
                engine.close()

            self.assertTrue(rep.sqlite_cold_reopen_verified)
            self.assertTrue(rep.taxonomy_zoom_verified)
            self.assertEqual(rep.lateral_bridges_wired, 3)
            self.assertEqual(rep.ethics_hazards_vetoed, 2)
            self.assertEqual(rep.ethics_leaks, 0)
            self.assertGreaterEqual(rep.extended_run_integrity_e, 0.99)
            self.assertGreaterEqual(rep.extended_run_ia_vs_unbinned_dump, 2.0)


if __name__ == "__main__":
    unittest.main()
