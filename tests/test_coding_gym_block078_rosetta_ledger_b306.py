"""Unit tests for Brick 306 (Suite 323 / Glion v8.9.0): Coding Gym BLOCK-078 SemanticTranslationRosettaLedger."""

from __future__ import annotations

import unittest

from sim_env.coding_gym_block078_rosetta_ledger_b306 import (
    WayfarerV890CodingGymBlock078Shell,
)
from sim_env.coding_gym_block078_rosetta_ledger_benchmark_b306 import (
    run_coding_gym_block078_benchmark,
)


class TestCodingGymBlock078B306(unittest.TestCase):
    def test_block078_k2_synthesis_and_deployment(self) -> None:
        shell = WayfarerV890CodingGymBlock078Shell(seed=17)
        res = shell.run_coding_gym_block078_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-078")
        self.assertEqual(res.base_blocks, 77)
        self.assertEqual(res.active_blocks_after_deploy, 78)
        self.assertEqual(res.k_blocks_live, 2)
        self.assertEqual(res.gym_stages_passed, 4)
        self.assertEqual(res.semantic_ruptures, 0)
        self.assertGreaterEqual(res.min_conceptual_fidelity, 0.90)
        self.assertGreaterEqual(res.min_dialect_pluralism, 0.90)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_coding_gym_block078_benchmark()
        r2 = run_coding_gym_block078_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
