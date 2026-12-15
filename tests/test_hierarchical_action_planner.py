"""Unit tests for Brick 77 HierarchicalActionPlanner (3-horizon chaining & dynamic replanning)."""

from __future__ import annotations

import unittest

from model_avatar import HierarchicalActionPlanner


class TestHierarchicalActionPlanner(unittest.TestCase):
    def test_two_horizon_chaining_replanning_and_renewal(self) -> None:
        rep = HierarchicalActionPlanner().run_two_horizon_benchmark()
        self.assertEqual(rep.long_term_goals_completed, 2)
        self.assertEqual(rep.next_goal_spawned_id, "ltg_3_cross_civilization_synthesis")
        self.assertLessEqual(rep.final_dist_goal1, 0.06)
        self.assertLessEqual(rep.final_dist_goal2, 0.06)
        self.assertGreaterEqual(rep.internal_actions_executed, 3)
        self.assertEqual(rep.shocks_encountered, 3)
        self.assertGreaterEqual(rep.dynamic_replans_succeeded, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
