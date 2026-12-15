"""Unit tests for Brick 97: Data, Worldview-Informed Perspective & Spiral Method Re-Interpretation."""

from __future__ import annotations

import unittest

from model_avatar import SpiralPerspectiveEngine


class TestSpiralPerspectiveLearning(unittest.TestCase):
    def test_worldview_driven_perspective_and_spiral_reinterpretation(self) -> None:
        rep = SpiralPerspectiveEngine().run_spiral_reflection()
        self.assertEqual(rep.artifacts_reviewed, 6)
        self.assertEqual(rep.spiral_passes, 3)
        self.assertLess(rep.pass1_mean_f1, rep.pass2_mean_f1)
        self.assertLess(rep.pass2_mean_f1, rep.pass3_mean_f1)
        self.assertGreaterEqual(rep.pass3_mean_f1, 0.95)
        self.assertGreater(rep.spiral_ia_ratio, 2.0)
        self.assertGreaterEqual(rep.total_new_patterns_on_revisit, 10)
        self.assertEqual(rep.false_pattern_apophenia_count, 0)
        self.assertTrue(rep.raw_data_integrity_verified)
        self.assertEqual(rep.epistemic_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
