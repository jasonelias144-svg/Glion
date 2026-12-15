"""Unit tests for Brick 142: SequentialCleanupPolymatroidDelayEngine."""

from __future__ import annotations

import unittest

from model_avatar import (
    CANONICAL_MA02_AUDITS,
    LATERAL_MA02_BRIDGES,
    SequentialCleanupPolymatroidDelayEngine,
)


class TestSequentialCleanupPolymatroidDelayEngine(unittest.TestCase):
    def test_constants(self) -> None:
        self.assertEqual(len(CANONICAL_MA02_AUDITS), 5)
        self.assertEqual(len(LATERAL_MA02_BRIDGES), 3)

    def test_portable_fallback_ma02(self) -> None:
        engine = SequentialCleanupPolymatroidDelayEngine()
        try:
            rep = engine.run_ma02_session(
                use_real_file_if_present=False,
                session_id="test_brick142_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_file)
        self.assertEqual(rep.theorems_detected_in_text, 7)
        self.assertLess(rep.cswap_max_kraus_err, 1e-15)
        self.assertEqual(rep.barrel4_3quad_min_undos, 2)
        self.assertAlmostEqual(rep.n1_floquet_modulus, 1.039514, places=5)
        self.assertAlmostEqual(rep.t_inf_z01, 201.375920, places=4)
        self.assertLess(rep.t_inf_z01, rep.t_k100_z01)
        self.assertLess(rep.t_k100_z01, rep.t_dir_z01)
        self.assertAlmostEqual(rep.k_dead_220, 4.6396, places=2)
        self.assertAlmostEqual(rep.pooling_vol_ratio, 1152.0 / 697.0, places=5)
        self.assertGreater(rep.sliver_s_lb_rat_25, 36.25)
        self.assertAlmostEqual(rep.shared_s_star_k25, 49.871770, places=5)
        self.assertAlmostEqual(rep.m2_ell_max, 17.32868, places=4)
        self.assertAlmostEqual(rep.m1_lam_l5, 0.06298, places=4)
        self.assertLess(rep.delay_identity_max_err, 1e-4)
        self.assertEqual(rep.audits_passed, 5)
        self.assertEqual(rep.audits_total, 5)
        self.assertGreaterEqual(rep.utility_u_ma02, 0.99)
        self.assertGreaterEqual(rep.ma02_ia_vs_best_baseline, 2.00)
        self.assertEqual(rep.lateral_bridges_wired, 3)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_ma02_verified)
        self.assertEqual(rep.ma02_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
