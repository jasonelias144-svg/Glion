"""Unit tests for Brick 239 (Suite 256 / Glion v8.0.0) — SynapticCascade-Homeo."""

from __future__ import annotations

import unittest

from neurogenesis.synaptic_cascade_homeo_b239 import (
    BennaFusiCascade,
    SignSafeHomeostasis,
    WriteLockedMemoryGate,
    build_glion_synaptic_cascade_homeo,
)
from sim_env.synaptic_cascade_homeo_benchmark_b239 import run_synaptic_cascade_homeo_benchmark


class TestSynapticCascadeHomeoB239(unittest.TestCase):
    def test_benna_fusi_exact_mass_conservation(self) -> None:
        bf = BennaFusiCascade(terminal_leak=0.0)
        for _ in range(15):
            bf.step(stimulus=1.0)
        m0 = bf.weighted_mass()
        for _ in range(30):
            bf.step(stimulus=0.0)
            self.assertAlmostEqual(bf.weighted_mass(), m0, places=13)

    def test_sign_safe_homeostasis_all_domains(self) -> None:
        for domain in ([2.0], [-2.0], [-1.0, 1.0]):
            h = SignSafeHomeostasis(target=0.7, lr_gain=0.35, lr_bias=0.35)
            for _ in range(200):
                y = h.adapt_batch(domain)
            self.assertLess(abs(0.7 - y), 0.01)

    def test_write_locked_gate_and_glion_shell(self) -> None:
        gate = WriteLockedMemoryGate(dim=2)
        gate.process_memory_event([1.0, -1.0], gate_op="LATCH", rule_id="A")
        for _ in range(60):
            gate.process_memory_event([9.0, 9.0], gate_op="IGNORE")
        self.assertEqual(gate.slot, [1.0, -1.0])
        self.assertEqual(gate.distractors_ignored, 60)

        shell = build_glion_synaptic_cascade_homeo(dim=4)
        self.assertEqual(shell.canonical_name, "Glion[SynapticCascade-Homeo]")
        self.assertLessEqual(shell.state_bytes(), 768)
        out = shell.infer("consolidate cascade", context={"stimulus": 0.4})
        self.assertIn("SYNAPTIC_CASCADE_HOMEO", out.payload)

    def test_five_seed_benchmark_and_determinism(self) -> None:
        s1 = run_synaptic_cascade_homeo_benchmark()
        s2 = run_synaptic_cascade_homeo_benchmark()
        self.assertEqual(s1.result_sha256, s2.result_sha256)
        self.assertLessEqual(s1.mass_conservation_max_err, 1e-14)
        self.assertGreater(s1.cascade_rebound_u0, 0.4)
        self.assertLess(s1.deep_zeroed_rebound_u0, 0.0)
        self.assertLess(s1.leaked_sustained_norm, 0.30 * s1.unleaked_sustained_norm)
        self.assertLess(s1.homeo_neg_final_err, 0.01)
        self.assertEqual(s1.locked_60distractor_err, 0.0)
        self.assertLess(s1.ema_learned_mse, s1.ema_persistence_mse)
        self.assertLess(s1.ema_learned_mse, s1.ema_frozen_mse)
        self.assertLess(s1.ema_learned_mse, s1.ema_slow_mse)
        self.assertLessEqual(s1.restore_max_diff, 1e-15)
        self.assertTrue(s1.glion_safe)
        self.assertTrue(s1.hot_cache_le16)


if __name__ == "__main__":
    unittest.main()
