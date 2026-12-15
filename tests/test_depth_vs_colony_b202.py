"""Unit tests for Brick 202 (Suite 219): Vertical Depth (Order-3) vs Horizontal Colony16 Scaling."""
from __future__ import annotations

import unittest

from sim_env.depth_vs_colony_scaling_b202 import DepthVsColonyScalingEngine


class TestDepthVsColonyB202(unittest.TestCase):
    def test_scaling_benchmark_and_catastrophe_survival(self) -> None:
        rep = DepthVsColonyScalingEngine.run_scaling_benchmark(seeds=(7, 19), bins=8)
        self.assertTrue(rep.conservation_verified)
        self.assertTrue(rep.cold_replay_verified)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertEqual(len(rep.contenders), 6)
        self.assertTrue(rep.winner_composite.startswith("Colony16["))


if __name__ == "__main__":
    unittest.main()
