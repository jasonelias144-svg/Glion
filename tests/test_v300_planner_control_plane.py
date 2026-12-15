"""Unit tests for v3.0.0 /planner Hierarchical Action Planner snapshot."""

from __future__ import annotations

import unittest

from model_avatar import HierarchicalActionPlanner


class TestV300PlannerControlPlane(unittest.TestCase):
    def test_planner_snapshot_clean(self) -> None:
        snap = HierarchicalActionPlanner.run_demo_snapshot()
        self.assertEqual(snap["long_term_goals_completed"], 2)
        self.assertEqual(snap["next_goal_spawned_id"], "ltg_3_cross_civilization_synthesis")
        self.assertGreaterEqual(snap["internal_actions_executed"], 3)
        self.assertGreaterEqual(snap["dynamic_replans_succeeded"], 2)
        self.assertEqual(snap["sandbox_truth_leaks"], 0)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
