"""Unit tests for Brick 301 (Suite 318 / Glion v8.8.0): Coding Gym BLOCK-075 EarlyDriftDefeaterRadar."""

from __future__ import annotations

import unittest

from sim_env.coding_gym_block075_drift_radar_b301 import (
    WayfarerV880CodingGymBlock075Shell,
)
from sim_env.coding_gym_block075_drift_radar_benchmark_b301 import (
    run_coding_gym_block075_benchmark,
)


class TestCodingGymBlock075B301(unittest.TestCase):
    def test_charter_ingestion_j3_deployment_and_mutation_defense(self) -> None:
        shell = WayfarerV880CodingGymBlock075Shell(seed=42, num_epochs=16)
        res = shell.run_coding_gym_block075_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-075")
        self.assertEqual(res.block_code, "J3_EarlyDriftDefeaterRadar")
        self.assertEqual(res.base_blocks, 72)
        self.assertEqual(res.active_blocks_after_deploy, 75)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.gym_stages_passed, 4)
        self.assertEqual(res.missed_breaches, 0)
        self.assertEqual(res.early_detection_rate, 1.0)
        self.assertGreaterEqual(res.min_lead_epochs, 3)
        self.assertGreaterEqual(res.governed_radar_health, 0.90)
        self.assertGreaterEqual(res.radar_lift, 0.65)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertEqual(res.mutations_attempted, 4)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_coding_gym_block075_benchmark()
        r2 = run_coding_gym_block075_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.charter_verified_rate, 1.0)
        self.assertEqual(r1.active_blocks_after_deploy, 75)
        self.assertEqual(r1.total_missed_breaches, 0)
        self.assertEqual(r1.mutation_block_rate, 1.0)
        self.assertEqual(r1.deployment_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
