"""Unit tests for v3.1.0 /longitudinal 7-day Longitudinal Evolution snapshot."""

from __future__ import annotations

import unittest

from model_avatar import LongitudinalEvolutionEngine


class TestV310LongitudinalControlPlane(unittest.TestCase):
    def test_longitudinal_snapshot_clean(self) -> None:
        snap = LongitudinalEvolutionEngine.run_demo_snapshot()
        self.assertEqual(snap["total_days"], 7)
        self.assertEqual(snap["total_hours_simulated"], 168)
        self.assertEqual(snap["long_term_goals_completed"], 3)
        self.assertTrue(snap["mastery_monotonic"])
        self.assertEqual(snap["nights_adenosine_cleared"], 7)
        self.assertEqual(snap["burnout_days"], 0)
        self.assertEqual(snap["sandbox_truth_leaks"], 0)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
