"""Unit tests for Brick 238 (Suite 255 / Glion v8.0.0) — NeuroSeed-Core."""

from __future__ import annotations

import unittest

from neurogenesis.neuroseed_core_b238 import (
    NeuroSeedCore,
    build_glion_neuroseed_core,
)
from sim_env.neuroseed_core_benchmark_b238 import run_neuroseed_core_benchmark


class TestNeuroSeedCoreB238(unittest.TestCase):
    def test_exact_zero_perturbation_mitosis(self) -> None:
        net = NeuroSeedCore(in_dim=3, out_dim=2, init_hidden=2, seed=11)
        probes = [[0.5, -0.3, 0.8], [-1.0, 0.2, -0.4], [0.0, 0.0, 0.0]]
        before = [net.invoke(p)[0] for p in probes]
        ids = net.mitosis(0, epsilon=0.0, preserve_moments=True)
        self.assertEqual(net.hidden_count, 3)
        self.assertEqual(len(ids), 2)
        after = [net.invoke(p)[0] for p in probes]
        for b, a in zip(before, after):
            for xb, xa in zip(b, a):
                self.assertAlmostEqual(xb, xa, places=15)

    def test_snapshot_restore_exact_continuation(self) -> None:
        a = NeuroSeedCore(in_dim=2, out_dim=1, init_hidden=2, seed=13, operational_mode="probation")
        a.observe_feedback([0.4, -0.7], [0.9])
        snap = a.snapshot()
        b = NeuroSeedCore(in_dim=2, out_dim=1, init_hidden=1, seed=99)
        b.restore(snap)
        self.assertEqual(b.operational_mode, "probation")
        a.mitosis(0, epsilon=0.05)
        b.mitosis(0, epsilon=0.05)
        la = a.observe_feedback([-0.3, 0.6], [-0.5])
        lb = b.observe_feedback([-0.3, 0.6], [-0.5])
        self.assertAlmostEqual(la, lb, places=15)
        self.assertEqual(a.units[0].w_in, b.units[0].w_in)

    def test_glion_shell_adapter_interface(self) -> None:
        shell = build_glion_neuroseed_core(in_dim=2, out_dim=1, init_hidden=2, seed=7)
        self.assertEqual(shell.canonical_name, "Glion[NeuroSeed-Core]")
        self.assertLessEqual(shell.state_bytes(), 768)
        out = shell.infer("evaluate neuroseed", context={"x": [0.2, -0.4]})
        self.assertIn("NEUROSEED_CORE", out.payload)

    def test_five_seed_benchmark_and_determinism(self) -> None:
        s1 = run_neuroseed_core_benchmark()
        s2 = run_neuroseed_core_benchmark()
        self.assertEqual(s1.result_sha256, s2.result_sha256)
        self.assertLessEqual(s1.zero_eps_max_diff, 1e-15)
        self.assertLess(s1.mitotic_final_mse, 0.5 * s1.unsplit_final_mse)
        self.assertGreater(s1.daughter_l2_separation, 0.25)
        self.assertEqual(s1.frozen_weight_delta, 0.0)
        self.assertLess(s1.aged_weight_delta, s1.young_weight_delta)
        self.assertGreater(s1.frozen_parent_daughter_delta, 0.0)
        self.assertLessEqual(s1.restore_continuation_max_diff, 1e-15)
        self.assertTrue(s1.restore_mode_preserved)
        self.assertEqual(s1.fork_parent_max_diff, 0.0)
        self.assertLessEqual(s1.moment_preserved_post_mse, s1.moment_zeroed_post_mse)
        self.assertTrue(s1.glion_safe)
        self.assertTrue(s1.hot_cache_le16)


if __name__ == "__main__":
    unittest.main()
