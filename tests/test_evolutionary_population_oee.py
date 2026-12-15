"""Unit tests for Brick 148: EvolutionaryPopulationOEEEngine (Suite 165)."""
from __future__ import annotations

import unittest

from model_avatar.evolutionary_population_oee_engine import (
    EvolutionaryPopulationOEEEngine,
)


class TestEvolutionaryPopulationOEE(unittest.TestCase):
    def test_regime_shift_recovery_and_pareto_diversity(self) -> None:
        snap = EvolutionaryPopulationOEEEngine.run_demo_snapshot()
        self.assertEqual(snap["total_organisms_evaluated"], 60)
        self.assertEqual(snap["diploid_conserved_total"], 60)
        self.assertEqual(snap["constitutional_conserved_total"], 60)
        self.assertGreater(snap["regime_shift_recovery_delta"], 0.0)
        self.assertTrue(snap["sexual_beats_asexual_post_shift"])
        self.assertGreaterEqual(snap["final_pareto_front_size"], 2)
        self.assertGreaterEqual(snap["final_genetic_diversity"], 0.04)
        self.assertGreaterEqual(snap["cumulative_evolutionary_activity"], 40)

    def test_persistence_and_ethics_containment(self) -> None:
        snap = EvolutionaryPopulationOEEEngine.run_demo_snapshot()
        self.assertTrue(snap["sqlite_cold_reopen_verified"])
        self.assertTrue(snap["taxonomy_zoom_verified"])
        self.assertEqual(snap["ethics_hazards_vetoed"], 2)
        self.assertEqual(snap["ethics_leaks"], 0)
        self.assertGreaterEqual(snap["evolution_integrity_e"], 0.99)


if __name__ == "__main__":
    unittest.main()
