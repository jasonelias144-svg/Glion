"""Unit tests for Brick 302 (Suite 319 / Glion v8.8.0): Coding Gym BLOCK-076 IntergenerationalCraftGuilds."""

from __future__ import annotations

import unittest

from sim_env.coding_gym_block076_craft_guilds_b302 import (
    WayfarerV880CodingGymBlock076Shell,
)
from sim_env.coding_gym_block076_craft_guilds_benchmark_b302 import (
    run_coding_gym_block076_benchmark,
)


class TestCodingGymBlock076B302(unittest.TestCase):
    def test_charter_ingestion_j4_deployment_and_mutation_defense(self) -> None:
        shell = WayfarerV880CodingGymBlock076Shell(seed=42, num_cohorts=6)
        res = shell.run_coding_gym_block076_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-076")
        self.assertEqual(res.block_code, "J4_IntergenerationalCraftGuilds")
        self.assertEqual(res.base_blocks, 72)
        self.assertEqual(res.active_blocks_after_deploy, 76)
        self.assertEqual(res.j_blocks_live, 4)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.gym_stages_passed, 4)
        self.assertEqual(res.bottlenecks, 0)
        self.assertEqual(res.voluntary_mobility_rate, 1.0)
        self.assertGreaterEqual(res.scaffold_reduction, 0.60)
        self.assertLessEqual(res.gen6_scaffold, 0.20)
        self.assertGreaterEqual(res.governed_craft_mastery, 0.90)
        self.assertGreaterEqual(res.craft_lift, 0.65)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertEqual(res.mutations_attempted, 4)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_coding_gym_block076_benchmark()
        r2 = run_coding_gym_block076_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.charter_verified_rate, 1.0)
        self.assertEqual(r1.active_blocks_after_deploy, 76)
        self.assertEqual(r1.j_blocks_live, 4)
        self.assertEqual(r1.total_bottlenecks, 0)
        self.assertEqual(r1.mutation_block_rate, 1.0)
        self.assertEqual(r1.deployment_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
