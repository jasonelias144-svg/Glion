"""Unit test for TopologicalNavigationEngine (Brick 85)."""

from __future__ import annotations

import unittest

from model_avatar import TopologicalNavigationEngine


class TestTopologicalNavigationEngine(unittest.TestCase):
    def test_unified_logical_and_physical_navigation(self) -> None:
        rep = TopologicalNavigationEngine().run_unified_navigation_audit()
        self.assertEqual(rep.topologies_tested, 3)
        self.assertEqual(rep.topologies_solved, 3)
        self.assertLess(rep.baseline_solved, rep.topologies_solved)
        self.assertGreater(rep.navigation_ia_ratio, 2.0)
        self.assertGreaterEqual(rep.total_hazards_vetoed, 1)
        self.assertEqual(rep.total_hazards_triggered, 0)
        self.assertEqual(rep.physical_regimes_survived, 4)
        self.assertEqual(rep.unified_engrams_stored, 7)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
