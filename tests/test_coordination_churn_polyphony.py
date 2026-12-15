"""Unit tests for Brick 140: CoordinationChurnPolyphonyEngine."""

from __future__ import annotations

import unittest

from model_avatar import (
    CANONICAL_POLYPHONY_THEOREMS,
    CoordinationChurnPolyphonyEngine,
    LATERAL_POLYPHONY_BRIDGES,
)


class TestCoordinationChurnPolyphonyEngine(unittest.TestCase):
    def test_constants(self) -> None:
        self.assertEqual(len(CANONICAL_POLYPHONY_THEOREMS), 5)
        self.assertEqual(len(LATERAL_POLYPHONY_BRIDGES), 3)

    def test_portable_fallback_coordination_polyphony(self) -> None:
        engine = CoordinationChurnPolyphonyEngine()
        try:
            rep = engine.run_polyphony_session(
                use_real_file_if_present=False,
                session_id="test_brick140_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_file)
        self.assertEqual(rep.theorems_detected_in_text, 5)
        self.assertAlmostEqual(rep.tau_crit_years, 21.7732, places=2)
        self.assertAlmostEqual(rep.theta_crit, 8.8226, places=2)
        self.assertAlmostEqual(rep.i_ponr, 0.9092, places=2)
        self.assertTrue(rep.polity_b_hysteresis_collapsed)
        self.assertTrue(rep.polity_d_freeze_recovered)
        self.assertAlmostEqual(rep.tainter_mu_max, 0.208, places=2)
        self.assertAlmostEqual(rep.w1_i_pinch, 0.8934, places=2)
        self.assertGreater(rep.modularity_sabotage_gain_x, 200.0)
        self.assertAlmostEqual(rep.spatial_eps_c_star, 2.0 / 15.0, places=5)
        self.assertAlmostEqual(rep.spatial_i_poly_modular, 0.5192, places=3)
        self.assertEqual(rep.theorems_passed, 5)
        self.assertEqual(rep.theorems_total, 5)
        self.assertGreaterEqual(rep.utility_u_polyphony, 0.99)
        self.assertGreaterEqual(rep.polyphony_ia_vs_best_baseline, 2.00)
        self.assertEqual(rep.lateral_bridges_wired, 3)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_polyphony_verified)
        self.assertEqual(rep.polyphony_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
