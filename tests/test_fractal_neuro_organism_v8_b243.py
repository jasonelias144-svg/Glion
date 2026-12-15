"""Unit tests for Brick 243 (Suite 260 / Glion v8.0.0 Capstone) — FractalNeuroOrganism-v8."""

from __future__ import annotations

import unittest

from neurogenesis.fractal_neuro_organism_v8_b243 import (
    build_glion_fractal_neuro_organism_v8,
)
from sim_env.fractal_neuro_organism_v8_benchmark_b243 import (
    run_fractal_neuro_organism_v8_benchmark,
)


class TestFractalNeuroOrganismV8B243(unittest.TestCase):
    def test_glion_shell_adapter_interface(self) -> None:
        shell = build_glion_fractal_neuro_organism_v8(n_islands=4, per_island=2, seed=7)
        self.assertEqual(shell.canonical_name, "Glion[FractalNeuroOrganism-v8]")
        self.assertLessEqual(shell.state_bytes(), 1024)
        out = shell.infer("coordinate neurogenic archipelago")
        self.assertIn("FRACTAL_NEURO_V8", out.payload)

    def test_five_seed_capstone_benchmark_and_determinism(self) -> None:
        s1 = run_fractal_neuro_organism_v8_benchmark()
        s2 = run_fractal_neuro_organism_v8_benchmark()
        self.assertEqual(s1.result_sha256, s2.result_sha256)
        self.assertGreaterEqual(s1.mean_births_per_org, 1.0)
        self.assertLessEqual(s1.max_bridge_birth_drift, 1e-15)
        self.assertEqual(s1.noise_spurious_births, 0)
        self.assertLess(s1.neuro_aba_combined_mse, s1.static_aba_combined_mse)
        self.assertLess(s1.neuro_regime_a_retention_mse, s1.static_regime_a_retention_mse)
        self.assertLess(s1.shared_prior_receiving_mse, 0.05)
        self.assertGreater(s1.prior_transfer_speedup_ratio, 3.0)
        self.assertEqual(s1.poison_spores_blocked_rate, 1.0)
        self.assertEqual(s1.tamper_spores_blocked_rate, 1.0)
        self.assertGreater(s1.benna_fusi_rebound_u0, 0.2)
        self.assertEqual(s1.wm_20distractor_err, 0.0)
        self.assertLessEqual(s1.archipelago_restore_max_diff, 1e-15)
        self.assertTrue(s1.glion_safe)
        self.assertTrue(s1.hot_cache_le16)


if __name__ == "__main__":
    unittest.main()
