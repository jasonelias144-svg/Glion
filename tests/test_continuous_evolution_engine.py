"""Unit tests for ContinuousEvolutionEngine (Epistemic Hunger & Creation Closure)."""

from __future__ import annotations

import unittest

from model_avatar import ContinuousEvolutionEngine


class TestContinuousEvolutionEngine(unittest.TestCase):
    def test_creation_expands_frontier_and_blocks_noise(self) -> None:
        rep = ContinuousEvolutionEngine.run_evolution_comparison(cycles=6)
        self.assertEqual(rep.verified_creations, 6)
        self.assertGreater(rep.final_frontier_size, rep.initial_frontier_size)
        self.assertTrue(rep.sustained_non_zero_hunger)
        self.assertEqual(rep.noise_traps_rejected, 2)
        self.assertGreater(rep.creation_completion_multiplier, 2.5)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
