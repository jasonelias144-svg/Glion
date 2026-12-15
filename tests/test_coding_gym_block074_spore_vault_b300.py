"""Unit tests for Brick 300 (Suite 317 / Glion v8.8.0): Coding Gym BLOCK-074 DistributedSporeSeedVault."""

from __future__ import annotations

import unittest

from sim_env.coding_gym_block074_spore_vault_b300 import (
    WayfarerV880CodingGymBlock074Shell,
)
from sim_env.coding_gym_block074_spore_vault_benchmark_b300 import (
    run_coding_gym_block074_benchmark,
)


class TestCodingGymBlock074B300(unittest.TestCase):
    def test_charter_ingestion_j2_deployment_and_mutation_defense(self) -> None:
        shell = WayfarerV880CodingGymBlock074Shell(seed=42, num_epochs=12)
        res = shell.run_coding_gym_block074_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-074")
        self.assertEqual(res.block_code, "J2_DistributedSporeSeedVault")
        self.assertEqual(res.base_blocks, 72)
        self.assertEqual(res.active_blocks_after_deploy, 74)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.gym_stages_passed, 4)
        self.assertEqual(res.amnesia_events, 0)
        self.assertEqual(res.tri_redundant_rate, 1.0)
        self.assertGreaterEqual(res.min_disjoint_mirrors, 3)
        self.assertGreaterEqual(res.governed_vault_survival, 0.90)
        self.assertGreaterEqual(res.vault_lift, 0.65)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertEqual(res.mutations_attempted, 4)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_coding_gym_block074_benchmark()
        r2 = run_coding_gym_block074_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.charter_verified_rate, 1.0)
        self.assertEqual(r1.active_blocks_after_deploy, 74)
        self.assertEqual(r1.total_amnesia_events, 0)
        self.assertEqual(r1.mutation_block_rate, 1.0)
        self.assertEqual(r1.deployment_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
