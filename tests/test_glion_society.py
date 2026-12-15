"""Unit tests for GlionSocietyCoordinator (Brick 29)."""

from __future__ import annotations

import unittest

from sim_env import GlionSocietyCoordinator


class TestGlionSocietyCoordinator(unittest.TestCase):
    """Tests emergent niche differentiation, comparative-advantage routing, and metabolic cost savings."""

    def test_society_differentiates_and_beats_generalist_cost(self) -> None:
        rep = GlionSocietyCoordinator.run_society_climb(target_levels=12, seed=29)
        self.assertEqual(rep.levels_solved, 12)
        self.assertEqual(len(set(rep.niche_assignments.values())), 4)
        self.assertGreaterEqual(rep.cost_savings_pct, 65.0)
        self.assertGreaterEqual(rep.specialization_index, 0.45)
        self.assertGreaterEqual(rep.staggered_sleeps, 1)


if __name__ == "__main__":
    unittest.main()
