"""Unit tests for Brick 153: ProceduralArchipelagoWorldEngine (Suite 170)."""
from __future__ import annotations

import unittest

from sim_env.procedural_archipelago_world import ProceduralArchipelagoWorldEngine


class TestProceduralArchipelagoWorld(unittest.TestCase):
    def test_procedural_gate_and_metapopulation_rescue(self) -> None:
        snap = ProceduralArchipelagoWorldEngine.run_demo_snapshot()
        self.assertEqual(snap["islands_admitted"], 4)
        self.assertEqual(snap["degenerate_candidates_rejected"], 2)
        self.assertTrue(snap["catastrophe_island_rescued"])
        self.assertGreaterEqual(snap["morphological_beta_diversity"], 0.08)
        self.assertTrue(snap["all_organisms_diploid"])
        self.assertTrue(snap["all_organisms_constitutional"])

    def test_persistence_and_containment(self) -> None:
        snap = ProceduralArchipelagoWorldEngine.run_demo_snapshot()
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)
        self.assertGreaterEqual(snap["archipelago_integrity_a"], 0.99)


if __name__ == "__main__":
    unittest.main()
