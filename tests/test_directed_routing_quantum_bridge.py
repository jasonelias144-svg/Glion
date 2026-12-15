"""Unit tests for Brick 141: DirectedRoutingQuantumBridgeEngine."""

from __future__ import annotations

import unittest

from model_avatar import (
    CANONICAL_BRIDGE_THEOREMS,
    DirectedRoutingQuantumBridgeEngine,
    LATERAL_BRIDGE_XREFS,
)


class TestDirectedRoutingQuantumBridgeEngine(unittest.TestCase):
    def test_constants(self) -> None:
        self.assertEqual(len(CANONICAL_BRIDGE_THEOREMS), 5)
        self.assertEqual(len(LATERAL_BRIDGE_XREFS), 3)

    def test_portable_fallback_directed_routing_quantum_bridge(self) -> None:
        engine = DirectedRoutingQuantumBridgeEngine()
        try:
            rep = engine.run_bridge_session(
                use_real_file_if_present=False,
                session_id="test_brick141_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_file)
        self.assertEqual(rep.theorems_detected_in_text, 6)
        self.assertLess(rep.lam_alternating, 0.0)
        self.assertGreater(rep.lam_grouped, 0.0)
        self.assertAlmostEqual(rep.mu_crit_exact, 0.207757864503, places=9)
        self.assertLess(rep.delay_n0_lam, 0.0)
        self.assertGreater(rep.delay_n1_lam, 0.0)
        self.assertAlmostEqual(rep.w_crit, 175.0 / 12.0, places=5)
        self.assertAlmostEqual(rep.gradient_cross_time, 1.85270, places=4)
        self.assertAlmostEqual(rep.state_20_0_deadline, 0.811344, places=5)
        self.assertAlmostEqual(rep.d_star, 1.0 / 35.0, places=6)
        self.assertAlmostEqual(rep.k_dagger_exact, 2.2463796243, places=6)
        self.assertAlmostEqual(rep.gain_sharpening_ratio, 6.14322, places=3)
        self.assertLess(rep.quantum_max_op_error, 1e-15)
        self.assertEqual(rep.anf_3bit_clifford, 128)
        self.assertEqual(rep.anf_3bit_nonclifford, 128)
        self.assertAlmostEqual(rep.dqi_toffoli_budget, 19.0 / 81.0, places=6)
        self.assertEqual(rep.adaptive_jobs_12_steps, 4096)
        self.assertEqual(rep.theorems_passed, 5)
        self.assertEqual(rep.theorems_total, 5)
        self.assertGreaterEqual(rep.utility_u_bridge, 0.99)
        self.assertGreaterEqual(rep.bridge_ia_vs_best_baseline, 2.00)
        self.assertEqual(rep.lateral_bridges_wired, 3)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_bridge_verified)
        self.assertEqual(rep.bridge_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
