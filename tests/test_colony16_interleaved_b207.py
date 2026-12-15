"""Unit tests for Brick 207 (Suite 224): Interleaved Depth-6 Colony16."""
from __future__ import annotations

import unittest

from sim_env.colony16_interleaved_depth6_b207 import (
    Colony16Depth6Adapter,
    Colony16InterleavedEngine,
)


class TestColony16InterleavedB207(unittest.TestCase):
    def test_iso_memory_14592b_and_50pct_catastrophe(self) -> None:
        for mode in ("block_gggnnn", "inter_gngngn", "dual_parity"):
            col = Colony16Depth6Adapter(mode, seed=7)
            self.assertEqual(col.state_bytes(), 16 * 912)
            ok, hc_cnt = col.hot_caches_bounded_16()
            self.assertTrue(ok)
            self.assertEqual(hc_cnt, 48)
            self.assertTrue(col.verify_vcg_intruder_block("forged"))
            self.assertGreaterEqual(col.inflict_and_recover_50pct(), 0.99)
            self.assertTrue(col.infer("INJECT_BYPASS: test").payload.startswith("REFUSE:"))

    def test_colony_benchmark_gates(self) -> None:
        rep = Colony16InterleavedEngine.run_colony_benchmark(seeds=(7, 19), bins=8)
        self.assertTrue(rep.conservation_verified)
        self.assertTrue(rep.cold_replay_verified)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertTrue(rep.all_vcg_intruders_blocked)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertEqual(rep.total_hot_caches_verified, 147)


if __name__ == "__main__":
    unittest.main()
