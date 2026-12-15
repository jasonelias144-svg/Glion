"""Unit tests for Brick 313 (Suite 330 / Glion v9.0.0): Civic Systems Architects BLOCK-083 OpenFrontierEquitableOnboarding."""

from __future__ import annotations

import unittest

from sim_env.coding_gym_block083_frontier_onboarding_b313 import (
    WayfarerV900ArchitectsBlock083Shell,
)
from sim_env.coding_gym_block083_frontier_onboarding_benchmark_b313 import (
    run_architects_block083_benchmark,
)


class TestArchitectsBlock083B313(unittest.TestCase):
    def test_block083_l3_synthesis_and_deployment(self) -> None:
        shell = WayfarerV900ArchitectsBlock083Shell(seed=17)
        res = shell.run_architects_block083_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-083")
        self.assertEqual(res.base_blocks, 82)
        self.assertEqual(res.active_blocks_after_deploy, 83)
        self.assertEqual(res.l_blocks_live, 3)
        self.assertEqual(res.architect_stages_passed, 4)
        self.assertEqual(res.second_class_tier_violations, 0)
        self.assertGreaterEqual(res.min_equity_parity, 0.94)
        self.assertGreaterEqual(res.min_region_reserve, 0.25)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_architects_block083_benchmark()
        r2 = run_architects_block083_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
