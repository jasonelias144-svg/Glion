"""Unit tests for Brick 314 (Suite 331 / Glion v9.0.0): Civic Systems Architects BLOCK-084 GenerationalLivingConsentAudit."""

from __future__ import annotations

import unittest

from sim_env.coding_gym_block084_living_consent_b314 import (
    WayfarerV900ArchitectsBlock084Shell,
)
from sim_env.coding_gym_block084_living_consent_benchmark_b314 import (
    run_architects_block084_benchmark,
)


class TestArchitectsBlock084B314(unittest.TestCase):
    def test_block084_l4_synthesis_and_deployment(self) -> None:
        shell = WayfarerV900ArchitectsBlock084Shell(seed=17)
        res = shell.run_architects_block084_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-084")
        self.assertEqual(res.base_blocks, 83)
        self.assertEqual(res.active_blocks_after_deploy, 84)
        self.assertEqual(res.j_blocks_live, 4)
        self.assertEqual(res.k_blocks_live, 4)
        self.assertEqual(res.l_blocks_live, 4)
        self.assertEqual(res.specialist_guilds_active, 5)
        self.assertEqual(res.architect_stages_passed, 4)
        self.assertEqual(res.dead_hand_dogma_failures, 0)
        self.assertEqual(res.generational_renewals_verified, 8)
        self.assertGreaterEqual(res.min_living_consent, 0.94)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_architects_block084_benchmark()
        r2 = run_architects_block084_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
