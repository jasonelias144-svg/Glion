"""Unit tests for Brick 240 (Suite 257 / Glion v8.0.0) — CriticGated-Neurogenesis."""

from __future__ import annotations

import unittest

from neurogenesis.critic_gated_neurogenesis_b240 import (
    CriticGatedNeurogenesis,
    build_glion_critic_gated_neurogenesis,
)
from sim_env.critic_gated_neurogenesis_benchmark_b240 import run_critic_gated_neurogenesis_benchmark


class TestCriticGatedNeurogenesisB240(unittest.TestCase):
    def test_glion_shell_adapter_interface(self) -> None:
        shell = build_glion_critic_gated_neurogenesis(in_dim=3, out_dim=1, init_hidden=1, seed=7)
        self.assertEqual(shell.canonical_name, "Glion[CriticGated-Neurogenesis]")
        self.assertLessEqual(shell.state_bytes(), 768)
        out = shell.infer("evaluate critic", context={"x": [0.2, -0.3, 1.0]})
        self.assertIn("CRITIC_GATED_NEUROGENESIS", out.payload)

    def test_snapshot_restore_roundtrip(self) -> None:
        a = CriticGatedNeurogenesis(in_dim=3, out_dim=1, init_hidden=1, seed=11)
        a.seed_net.observe_feedback([0.5, -0.2, 1.0], [0.6])
        a.consolidate_mature_units()
        snap = a.snapshot()
        b = CriticGatedNeurogenesis(in_dim=3, out_dim=1, init_hidden=1, seed=99)
        b.restore(snap)
        self.assertTrue(b.seed_net.units[0].frozen)
        self.assertEqual(a.seed_net.invoke([0.5, -0.2, 1.0])[0], b.seed_net.invoke([0.5, -0.2, 1.0])[0])

    def test_five_seed_benchmark_and_determinism(self) -> None:
        s1 = run_critic_gated_neurogenesis_benchmark()
        s2 = run_critic_gated_neurogenesis_benchmark()
        self.assertEqual(s1.result_sha256, s2.result_sha256)
        self.assertGreaterEqual(s1.critic_enabled_births, 1.0)
        self.assertEqual(s1.critic_disabled_births, 0)
        self.assertLessEqual(s1.max_birth_drift, 1e-15)
        self.assertEqual(s1.noise_spurious_births, 0)
        self.assertLess(s1.critic_aba_combined_mse, s1.static_matched_combined_mse)
        self.assertLess(s1.critic_aba_combined_mse, s1.no_growth_combined_mse)
        self.assertLess(s1.critic_regime_a_retention_mse, s1.static_regime_a_retention_mse)
        self.assertGreaterEqual(s1.mean_units_pruned, 2.0)
        self.assertLess(s1.prune_mse_delta, 1e-3)
        self.assertLessEqual(s1.restore_max_diff, 1e-15)
        self.assertTrue(s1.glion_safe)
        self.assertTrue(s1.hot_cache_le16)


if __name__ == "__main__":
    unittest.main()
