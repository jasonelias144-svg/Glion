"""Unit tests for Brick 305 (Suite 322 / Glion v8.9.0): Coding Gym BLOCK-077 EcologicalCorridorRewildingMesh."""

from __future__ import annotations

import unittest

from sim_env.coding_gym_block077_eco_corridors_b305 import (
    WayfarerV890CodingGymBlock077Shell,
)
from sim_env.coding_gym_block077_eco_corridors_benchmark_b305 import (
    run_coding_gym_block077_benchmark,
)


class TestCodingGymBlock077B305(unittest.TestCase):
    def test_block077_k1_synthesis_and_deployment(self) -> None:
        shell = WayfarerV890CodingGymBlock077Shell(seed=17)
        res = shell.run_coding_gym_block077_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-077")
        self.assertEqual(res.base_blocks, 76)
        self.assertEqual(res.active_blocks_after_deploy, 77)
        self.assertEqual(res.k_blocks_live, 1)
        self.assertEqual(res.gym_stages_passed, 4)
        self.assertEqual(res.corridor_severances, 0)
        self.assertGreaterEqual(res.min_biodiversity_continuity, 0.85)
        self.assertGreaterEqual(res.min_region_reserve, 0.25)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_coding_gym_block077_benchmark()
        r2 = run_coding_gym_block077_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
