"""Unit test for WorldviewPuzzleEngine (Brick 91)."""

from __future__ import annotations

import unittest

from model_avatar import WorldviewPuzzleEngine


class TestWorldviewPuzzleEngine(unittest.TestCase):
    def test_jigsaw_worldview_percolation_and_acceleration(self) -> None:
        rep = WorldviewPuzzleEngine().run_worldview_discovery()
        self.assertEqual(rep.pieces_placed, 16)
        self.assertGreater(rep.final_clarity, 0.95)
        self.assertGreater(rep.avatar_self_clarity_final, 0.95)
        self.assertGreater(rep.acceleration_factor, 3.0)
        self.assertGreaterEqual(rep.peak_cluster_count, 3)
        self.assertEqual(rep.final_cluster_count, 1)
        self.assertEqual(rep.giant_component_ratio, 1.0)
        self.assertGreaterEqual(rep.revisions_applied, 1)
        self.assertLess(rep.curiosity_steps_to_80pct, rep.random_steps_to_80pct)
        self.assertGreater(rep.worldview_ia_ratio, 1.25)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
