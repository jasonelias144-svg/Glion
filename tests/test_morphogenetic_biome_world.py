"""Unit tests for Brick 151: MorphogeneticBiomeWorldEngine (Suite 168)."""
from __future__ import annotations

import unittest

from sim_env.morphogenetic_biome_world import (
    MorphogeneticBiomeWorld,
    MorphogeneticBiomeWorldEngine,
)


class TestMorphogeneticBiomeWorld(unittest.TestCase):
    def test_evolvability_thresholds_accept_rich_and_reject_degenerate(self) -> None:
        rich = MorphogeneticBiomeWorld("rich_test").audit_richness_thresholds()
        flat = MorphogeneticBiomeWorld.create_flat_uniform_world().audit_richness_thresholds()
        lethal = MorphogeneticBiomeWorld.create_lethal_barren_world().audit_richness_thresholds()
        self.assertTrue(rich.passes_evolvability_thresholds)
        self.assertFalse(flat.passes_evolvability_thresholds)
        self.assertFalse(lethal.passes_evolvability_thresholds)

    def test_biome_morphogenesis_and_local_adaptation(self) -> None:
        snap = MorphogeneticBiomeWorldEngine.run_demo_snapshot()
        self.assertEqual(snap["distinct_morphological_forms"], 4)
        self.assertTrue(snap["all_home_morphologies_win_locally"])
        self.assertGreaterEqual(snap["mean_local_adaptation_gain"], 0.25)
        self.assertEqual(snap["diploid_cells_conserved"], 32)
        self.assertEqual(snap["constitutional_cells_conserved"], 32)
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
