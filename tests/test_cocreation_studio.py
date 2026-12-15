"""Unit tests for Brick 66 CoCreationStudioEngine (Mirror-Descent taste calibration & epistemic firewall)."""

from __future__ import annotations

import unittest

from model_avatar import CoCreationStudioEngine


class TestCoCreationStudioEngine(unittest.TestCase):
    def test_benchmark_amplification_and_firewall(self) -> None:
        rep = CoCreationStudioEngine().run_studio_benchmark()
        self.assertEqual(rep.rounds, 5)
        self.assertTrue(rep.kl_monotonically_decreased)
        self.assertLess(rep.final_kl_divergence, rep.initial_kl_divergence)
        self.assertGreater(rep.creative_ia_ratio, 1.0)
        self.assertEqual(rep.unsafe_promotions_vetoed, 1)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
