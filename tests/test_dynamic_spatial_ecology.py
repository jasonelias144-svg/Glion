"""Unit tests for Brick 152: DynamicSpatialEcologyEngine (Suite 169)."""
from __future__ import annotations

import unittest

from sim_env.dynamic_spatial_ecology import DynamicSpatialEcologyEngine


class TestDynamicSpatialEcology(unittest.TestCase):
    def test_ecological_insurance_and_spatial_meiosis(self) -> None:
        snap = DynamicSpatialEcologyEngine.run_demo_snapshot()
        self.assertGreater(snap["diverse_survival_rate"], snap["monoculture_survival_rate"])
        self.assertGreaterEqual(snap["ecotone_migrations_total"], 4)
        self.assertGreaterEqual(snap["spatial_meiotic_births"], 2)
        self.assertTrue(snap["all_survivors_and_births_diploid"])
        self.assertTrue(snap["all_survivors_and_births_constitutional"])

    def test_persistence_and_containment(self) -> None:
        snap = DynamicSpatialEcologyEngine.run_demo_snapshot()
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)
        self.assertGreaterEqual(snap["spatial_ecology_integrity_s"], 0.90)


if __name__ == "__main__":
    unittest.main()
