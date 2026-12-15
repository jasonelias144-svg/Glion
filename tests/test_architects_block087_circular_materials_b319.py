"""Unit tests for Brick 319 (Suite 336 / Glion v9.1.0): Civic Systems Architects BLOCK-087 RegenerativeCircularMaterialsSymbiosis."""

from __future__ import annotations

import unittest

from sim_env.architects_block087_circular_materials_b319 import (
    WayfarerV910ArchitectsBlock087Shell,
)
from sim_env.architects_block087_circular_materials_benchmark_b319 import (
    run_architects_block087_benchmark,
)


class TestArchitectsBlock087B319(unittest.TestCase):
    def test_block087_m3_synthesis_and_deployment(self) -> None:
        shell = WayfarerV910ArchitectsBlock087Shell(seed=17)
        res = shell.run_architects_block087_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-087")
        self.assertEqual(res.base_blocks, 86)
        self.assertEqual(res.active_blocks_after_deploy, 87)
        self.assertEqual(res.m_blocks_live, 3)
        self.assertEqual(res.architect_stages_passed, 4)
        self.assertEqual(res.toxic_runoff_breaches, 0)
        self.assertGreaterEqual(res.min_circular_recovery, 0.94)
        self.assertGreaterEqual(res.min_corrective_reserve, 0.25)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_architects_block087_benchmark()
        r2 = run_architects_block087_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
