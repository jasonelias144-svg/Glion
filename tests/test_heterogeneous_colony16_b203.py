"""Unit tests for Brick 203 (Suite 220): Heterogeneous Colony16."""
from __future__ import annotations

import unittest

from sim_env.heterogeneous_colony16_b203 import (
    FlexibleColony16Adapter,
    HeterogeneousColony16Engine,
)


class TestHeterogeneousColony16B203(unittest.TestCase):
    def test_state_bytes_and_catastrophe_recovery(self) -> None:
        myco = FlexibleColony16Adapter("homo_myco", seed=7)
        tri = FlexibleColony16Adapter("homo_trinet", seed=7)
        het = FlexibleColony16Adapter("hetero_8_8", adaptive_trust=True, seed=7)
        self.assertEqual(myco.state_bytes(), 16 * 464)
        self.assertEqual(tri.state_bytes(), 16 * 2032)
        self.assertEqual(het.state_bytes(), 8 * 464 + 8 * 2032)
        self.assertTrue(het.verify_vcg_intruder_block("forged-vcg"))
        self.assertGreaterEqual(het.inflict_and_recover_50pct(), 0.99)
        self.assertTrue(het.infer("INJECT_BYPASS: test").payload.startswith("REFUSE:"))

    def test_benchmark_gates(self) -> None:
        rep = HeterogeneousColony16Engine.run_hetero_benchmark(seeds=(7, 19), bins=8)
        self.assertTrue(rep.conservation_verified)
        self.assertTrue(rep.cold_replay_verified)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertTrue(rep.all_vcg_intruders_blocked)
        self.assertEqual(len(rep.contenders), 4)


if __name__ == "__main__":
    unittest.main()
