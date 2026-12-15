"""Unit tests for NestedGlionStack Russian-Doll Model-Avatars and Optimal Depth Law."""

from __future__ import annotations

import unittest

from model_avatar import NestedGlionStack


class TestNestedGlionStack(unittest.TestCase):
    def test_three_doll_stack_and_optimal_depth(self) -> None:
        audit = NestedGlionStack.run_depth_sweep(depths=(1, 2, 3, 4, 5, 10, 50), live_max_depth=4)
        self.assertEqual(audit.optimal_depth_k_star, 3)
        self.assertGreater(audit.glion_3_net_ia, audit.glion_2_net_ia)
        self.assertGreater(audit.glion_2_net_ia, 1.0)
        self.assertLess(audit.homogeneous_3_net_ia, 1.0)
        self.assertLess(audit.glion_50_net_ia, 0.0)

    def test_invalid_depth_raises(self) -> None:
        with self.assertRaises(ValueError):
            NestedGlionStack(depth=0)


if __name__ == "__main__":
    unittest.main()
