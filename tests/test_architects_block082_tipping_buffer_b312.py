"""Unit tests for Brick 312 (Suite 329 / Glion v9.0.0): Specialist Guilds Charter & BLOCK-082 PlanetaryTippingPointEarlyBuffer."""

from __future__ import annotations

import unittest

from sim_env.coding_gym_block082_tipping_buffer_b312 import (
    WayfarerV900ArchitectsBlock082Shell,
)
from sim_env.coding_gym_block082_tipping_buffer_benchmark_b312 import (
    run_architects_block082_benchmark,
)


class TestArchitectsBlock082B312(unittest.TestCase):
    def test_specialist_guilds_and_block082_l2_deployment(self) -> None:
        shell = WayfarerV900ArchitectsBlock082Shell(seed=17)
        res = shell.run_architects_block082_cycle()
        self.assertEqual(res.specialist_guilds_chartered, 5)
        self.assertTrue(res.unilateral_guild_authority_zero)
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-082")
        self.assertEqual(res.base_blocks, 81)
        self.assertEqual(res.active_blocks_after_deploy, 82)
        self.assertEqual(res.l_blocks_live, 2)
        self.assertEqual(res.architect_stages_passed, 4)
        self.assertEqual(res.tipping_breaches, 0)
        self.assertGreaterEqual(res.min_lead_epochs, 4)
        self.assertGreaterEqual(res.min_tipping_stability, 0.90)
        self.assertGreaterEqual(res.min_region_reserve, 0.25)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_architects_block082_benchmark()
        r2 = run_architects_block082_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
