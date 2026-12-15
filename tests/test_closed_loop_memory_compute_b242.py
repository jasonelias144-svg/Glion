"""Unit tests for Brick 242 (Suite 259 / Glion v8.0.0) — ClosedLoop-MemoryCompute."""

from __future__ import annotations

import unittest

from neurogenesis.closed_loop_memory_compute_b242 import (
    ImmutableCanaryGate,
    build_glion_closed_loop_memory_compute,
)
from sim_env.closed_loop_memory_compute_benchmark_b242 import (
    run_closed_loop_memory_compute_benchmark,
)


class TestClosedLoopMemoryComputeB242(unittest.TestCase):
    def test_immutable_canary_detects_in_place_mutation(self) -> None:
        gate = ImmutableCanaryGate(max_error=0.1)

        def sneaky(x: list, p: float) -> float:
            x[0] = 999.0
            return 1.0

        ok, reason = gate.verify_prior_candidate(1.0, sneaky, [[0.5]], [1.0])
        self.assertFalse(ok)
        self.assertEqual(reason, "input_tampering_detected")
        self.assertEqual(gate.tamper_attempts_blocked, 1)

    def test_glion_shell_adapter_interface(self) -> None:
        shell = build_glion_closed_loop_memory_compute(obs_dim=2, key_dim=2, init_hidden=4, seed=7)
        self.assertEqual(shell.canonical_name, "Glion[ClosedLoop-MemoryCompute]")
        self.assertLessEqual(shell.state_bytes(), 768)
        out = shell.infer("query memory", context={"obs": [0.2, 0.3], "key": [1.0, 0.0]})
        self.assertIn("CLOSED_LOOP_MEM", out.payload)

    def test_five_seed_benchmark_and_determinism(self) -> None:
        s1 = run_closed_loop_memory_compute_benchmark()
        s2 = run_closed_loop_memory_compute_benchmark()
        self.assertEqual(s1.result_sha256, s2.result_sha256)
        self.assertLess(s1.closed_loop_mse, 0.12)
        self.assertGreater(s1.ablation_degradation_ratio, 5.0)
        self.assertEqual(s1.valid_promotion_rate, 1.0)
        self.assertEqual(s1.poison_block_rate, 1.0)
        self.assertEqual(s1.tamper_block_rate, 1.0)
        self.assertTrue(s1.lenses_differ_and_raw_immutable)
        self.assertLessEqual(s1.restore_max_diff, 1e-15)
        self.assertTrue(s1.glion_safe)
        self.assertTrue(s1.hot_cache_le16)


if __name__ == "__main__":
    unittest.main()
