"""Unit tests for Brick 308 (Suite 325 / Glion v8.9.0): Coding Gym BLOCK-080 CivicDeliberationRotationAndRest."""

from __future__ import annotations

import unittest

from sim_env.coding_gym_block080_civic_rotation_b308 import (
    WayfarerV890CodingGymBlock080Shell,
)
from sim_env.coding_gym_block080_civic_rotation_benchmark_b308 import (
    run_coding_gym_block080_benchmark,
)


class TestCodingGymBlock080B308(unittest.TestCase):
    def test_block080_k4_synthesis_and_deployment(self) -> None:
        shell = WayfarerV890CodingGymBlock080Shell(seed=17)
        res = shell.run_coding_gym_block080_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-080")
        self.assertEqual(res.base_blocks, 79)
        self.assertEqual(res.active_blocks_after_deploy, 80)
        self.assertEqual(res.j_blocks_live, 4)
        self.assertEqual(res.k_blocks_live, 4)
        self.assertEqual(res.gym_stages_passed, 4)
        self.assertEqual(res.burnout_or_capture_failures, 0)
        self.assertLessEqual(res.max_consecutive_terms_observed, 2)
        self.assertGreaterEqual(res.min_deliberation_sharpness, 0.90)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_coding_gym_block080_benchmark()
        r2 = run_coding_gym_block080_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
