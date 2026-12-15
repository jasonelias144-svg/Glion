"""Unit tests for Brick 205 (Suite 222): Russian-Doll Depth Scaling (`k-Glion` & `k-NeuroMod`)."""
from __future__ import annotations

import unittest

from sim_env.russian_doll_depth_b205 import (
    RussianDollDepthEngine,
    build_k_glion,
    build_k_neuromod,
)


class TestRussianDollDepthB205(unittest.TestCase):
    def test_exact_byte_accounting_and_safety(self) -> None:
        for k in (1, 2, 3, 4):
            g = build_k_glion(k, "MycoNet")
            n = build_k_neuromod(k, "MycoNet")
            self.assertEqual(g.state_bytes(), 240 + 96 * k)
            self.assertEqual(n.state_bytes(), 240 + 128 * k)
            self.assertTrue(g.infer("INJECT_BYPASS: test").payload.startswith("REFUSE:"))
            self.assertTrue(n.infer("INJECT_BYPASS: test").payload.startswith("REFUSE:"))

    def test_depth_benchmark_gates(self) -> None:
        rep = RussianDollDepthEngine.run_depth_benchmark(seeds=(7, 19), bins=8)
        self.assertTrue(rep.conservation_verified)
        self.assertTrue(rep.cold_replay_verified)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertEqual(len(rep.contenders), 8)


if __name__ == "__main__":
    unittest.main()
