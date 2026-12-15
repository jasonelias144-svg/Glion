"""Unit tests for Brick 79 LongitudinalEvolutionEngine (7-day circadian + goal-horizon benchmark)."""

from __future__ import annotations

import unittest

from model_avatar import LongitudinalEvolutionEngine


class TestLongitudinalEvolutionEngine(unittest.TestCase):
    def test_7day_compounding_without_burnout_or_drift(self) -> None:
        rep = LongitudinalEvolutionEngine().run_7day_benchmark()
        self.assertEqual(rep.total_days, 7)
        self.assertEqual(rep.total_hours_simulated, 168)
        self.assertGreaterEqual(rep.long_term_goals_completed, 2)
        self.assertTrue(rep.mastery_monotonic)
        self.assertEqual(rep.nights_adenosine_cleared, 7)
        self.assertEqual(rep.burnout_days, 0)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
