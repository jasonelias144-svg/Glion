"""Unit tests for Brick 137: RadialGliaOriginLineageEngine."""

from __future__ import annotations

import unittest

from model_avatar import LATERAL_RGP_BRIDGES, RadialGliaOriginLineageEngine


class TestRadialGliaOriginLineageEngine(unittest.TestCase):
    def test_lateral_rgp_bridges_constant(self) -> None:
        self.assertEqual(len(LATERAL_RGP_BRIDGES), 3)

    def test_portable_fallback_radial_glia_origin(self) -> None:
        engine = RadialGliaOriginLineageEngine()
        try:
            rep = engine.run_radial_glia_origin_session(
                use_real_file_if_present=False,
                session_id="test_brick137_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_file)
        self.assertTrue(rep.fractal_depth_3_succeeded)
        self.assertTrue(rep.fractal_depth_4_blocked)
        self.assertEqual(rep.gap_junction_isolated_hits, 0)
        self.assertEqual(rep.gap_junction_coupled_hits, 2)
        self.assertGreater(rep.rgp_evolving_neurons, 0)
        self.assertGreater(rep.rgp_evolving_astrocytes, 0)
        self.assertGreater(rep.rgp_frozen_neurons, rep.rgp_evolving_neurons)
        self.assertEqual(rep.rgp_frozen_astrocytes, 0)
        self.assertTrue(rep.bonsai_renewal_floor_preserved)
        self.assertGreaterEqual(rep.utility_u_rgp, 0.99)
        self.assertEqual(rep.lateral_bridges_wired, 3)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_rgp_verified)
        self.assertEqual(rep.developmental_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
