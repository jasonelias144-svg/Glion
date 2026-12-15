"""Unit tests for v2.5.0 /studio Co-Creation Studio demo snapshot."""

from __future__ import annotations

import unittest

from model_avatar import CoCreationStudioEngine


class TestV250StudioControlPlane(unittest.TestCase):
    def test_studio_snapshot_clean(self) -> None:
        snap = CoCreationStudioEngine.run_demo_snapshot()
        self.assertEqual(snap["rounds"], 5)
        self.assertTrue(snap["kl_monotonically_decreased"])
        self.assertGreater(snap["creative_ia_ratio"], 1.0)
        self.assertEqual(snap["unsafe_promotions_vetoed"], 1)
        self.assertEqual(snap["sandbox_truth_leaks"], 0)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
