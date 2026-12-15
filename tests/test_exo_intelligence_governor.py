"""Unit tests for ExoIntelligenceGovernor adaptive depth selection and static dominance."""

from __future__ import annotations

import unittest

from model_avatar import ExoIntelligenceGovernor


class TestExoIntelligenceGovernor(unittest.TestCase):
    def test_switching_thresholds_and_safety_floor(self) -> None:
        gov = ExoIntelligenceGovernor()
        k_low, _ = gov.select_optimal_depth(difficulty=0.10, hazard_risk=0.05)
        k_mid, _ = gov.select_optimal_depth(difficulty=0.45, hazard_risk=0.20)
        k_high, _ = gov.select_optimal_depth(difficulty=0.92, hazard_risk=0.30)
        k_risk, _ = gov.select_optimal_depth(difficulty=0.10, hazard_risk=0.80)

        self.assertEqual(k_low, 1)
        self.assertEqual(k_mid, 2)
        self.assertEqual(k_high, 3)
        self.assertGreaterEqual(k_risk, 2)

    def test_dominates_all_static_depths(self) -> None:
        snap = ExoIntelligenceGovernor.run_demo_snapshot()
        self.assertTrue(snap["dominates_all_static"])
        self.assertGreater(snap["gain_over_best_static_pct"], 0.0)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
