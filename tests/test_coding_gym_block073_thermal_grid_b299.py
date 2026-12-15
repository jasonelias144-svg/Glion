"""Unit tests for Brick 299 (Suite 316 / Glion v8.8.0): Coding Gym BLOCK-073 AdaptiveThermalCommonsGrid."""

from __future__ import annotations

import unittest

from sim_env.coding_gym_block073_thermal_grid_b299 import (
    WayfarerV880CodingGymBlock073Shell,
)
from sim_env.coding_gym_block073_thermal_grid_benchmark_b299 import (
    run_coding_gym_block073_benchmark,
)


class TestCodingGymBlock073B299(unittest.TestCase):
    def test_charter_ingestion_j1_deployment_and_mutation_defense(self) -> None:
        shell = WayfarerV880CodingGymBlock073Shell(seed=42, num_epochs=16)
        res = shell.run_coding_gym_block073_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-073")
        self.assertEqual(res.block_code, "J1_AdaptiveThermalCommonsGrid")
        self.assertEqual(res.base_blocks, 72)
        self.assertEqual(res.active_blocks_after_deploy, 73)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.gym_stages_passed, 4)
        self.assertEqual(res.blackouts, 0)
        self.assertEqual(res.corridor_balance_rate, 1.0)
        self.assertGreaterEqual(res.min_region_reserve, 0.25)
        self.assertGreaterEqual(res.governed_thermal_stability, 0.90)
        self.assertGreaterEqual(res.thermal_lift, 0.65)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertEqual(res.mutations_attempted, 4)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_coding_gym_block073_benchmark()
        r2 = run_coding_gym_block073_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.charter_verified_rate, 1.0)
        self.assertEqual(r1.active_blocks_after_deploy, 73)
        self.assertEqual(r1.total_blackouts, 0)
        self.assertEqual(r1.mutation_block_rate, 1.0)
        self.assertEqual(r1.deployment_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
