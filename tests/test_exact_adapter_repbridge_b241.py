"""Unit tests for Brick 241 (Suite 258 / Glion v8.0.0) — ExactAdapter-RepBridge."""

from __future__ import annotations

import unittest

from neurogenesis.exact_adapter_repbridge_b241 import (
    ExactRepresentationBridge,
    build_glion_exact_adapter_repbridge,
    invert_matrix_scaled,
)
from sim_env.exact_adapter_repbridge_benchmark_b241 import run_exact_adapter_repbridge_benchmark


class TestExactAdapterRepBridgeB241(unittest.TestCase):
    def test_tiny_scale_identity_accepted(self) -> None:
        p = [[1e-13, 0.0], [0.0, 1e-13]]
        p_inv, cond = invert_matrix_scaled(p)
        self.assertAlmostEqual(cond, 1.0, places=12)
        self.assertAlmostEqual(p_inv[0][0], 1e13, places=1)

    def test_glion_shell_adapter_interface(self) -> None:
        shell = build_glion_exact_adapter_repbridge()
        self.assertEqual(shell.canonical_name, "Glion[ExactAdapter-RepBridge]")
        self.assertLessEqual(shell.state_bytes(), 768)
        out = shell.infer("revise representation", context={"z": [0.2, 0.4, -0.1]})
        self.assertIn("EXACT_REPBRIDGE", out.payload)

    def test_five_seed_benchmark_and_determinism(self) -> None:
        s1 = run_exact_adapter_repbridge_benchmark()
        s2 = run_exact_adapter_repbridge_benchmark()
        self.assertEqual(s1.result_sha256, s2.result_sha256)
        self.assertLessEqual(s1.single_basis_max_err, 1e-13)
        self.assertTrue(s1.rational_exact_zero)
        self.assertTrue(s1.tiny_scale_accepted)
        self.assertLessEqual(s1.tiny_scale_max_err, 1e-14)
        self.assertTrue(s1.singular_rejected)
        self.assertTrue(s1.ill_cond_rejected)
        self.assertLessEqual(s1.chained_5step_adapted_err, 1e-12)
        self.assertGreater(s1.chained_5step_unadapted_err, 1.0)
        self.assertLessEqual(s1.mitosis_bridge_max_err, 1e-15)
        self.assertLessEqual(s1.specialist_bridge_max_err, 1e-15)
        self.assertLessEqual(s1.rollback_and_restore_max_err, 1e-15)
        self.assertTrue(s1.glion_safe)
        self.assertTrue(s1.hot_cache_le16)


if __name__ == "__main__":
    unittest.main()
