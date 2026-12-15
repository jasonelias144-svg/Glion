"""Unit tests for Brick 73 OscillatoryStateController (5-band brainwave mode switching & CFC)."""

from __future__ import annotations

import unittest

from model_avatar import OscillatoryStateController


class TestOscillatoryStateController(unittest.TestCase):
    def test_full_spectrum_switching_and_homeostasis(self) -> None:
        rep = OscillatoryStateController().run_situational_benchmark()
        self.assertEqual(rep.total_steps, 6)
        self.assertEqual(rep.mode_switch_accuracy, 1.0)
        self.assertEqual(rep.unique_bands_visited, 5)
        self.assertGreaterEqual(rep.peak_theta_gamma_cfc, 0.50)
        self.assertTrue(rep.burnout_prevented)
        self.assertGreater(rep.oscillatory_ia_ratio, 1.5)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
