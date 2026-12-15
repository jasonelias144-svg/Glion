"""Unit tests for v2.8.0 /dream-incubation and /brainwaves demo snapshots."""

from __future__ import annotations

import unittest

from model_avatar import DreamIncubationEngine, OscillatoryStateController


class TestV280DreamBrainwaveControlPlane(unittest.TestCase):
    def test_snapshots_clean(self) -> None:
        dr = DreamIncubationEngine.run_demo_snapshot()
        bw = OscillatoryStateController.run_demo_snapshot()
        self.assertGreater(dr["incubation_gain_ratio"], 1.0)
        self.assertEqual(dr["sandbox_truth_leaks"], 0)
        self.assertEqual(bw["mode_switch_accuracy"], 1.0)
        self.assertEqual(bw["unique_bands_visited"], 5)
        self.assertGreater(bw["oscillatory_ia_ratio"], 1.5)
        self.assertEqual(bw["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
