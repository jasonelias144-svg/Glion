"""Unit tests for CreativeExoMindSession."""

from __future__ import annotations

import unittest

from model_avatar import CreativeExoMindSession


class TestCreativeExoMind(unittest.TestCase):
    def test_unified_creative_exo_mind_session(self) -> None:
        snap = CreativeExoMindSession.run_demo_snapshot()
        self.assertEqual(snap["verified_creations"], 4)
        self.assertGreater(snap["final_frontier_size"], snap["initial_frontier_size"])
        self.assertGreater(snap["final_mastery"], 3.0)
        self.assertTrue(snap["sustained_non_zero_hunger"])
        self.assertEqual(snap["sandbox_truth_leaks"], 0)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
