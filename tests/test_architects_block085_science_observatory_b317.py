"""Unit tests for Brick 317 (Suite 334 / Glion v9.1.0): Civic Systems Architects BLOCK-085 OpenScientificCommonsObservatory."""

from __future__ import annotations

import unittest

from sim_env.architects_block085_science_observatory_b317 import (
    WayfarerV910ArchitectsBlock085Shell,
)
from sim_env.architects_block085_science_observatory_benchmark_b317 import (
    run_architects_block085_benchmark,
)


class TestArchitectsBlock085B317(unittest.TestCase):
    def test_block085_m1_synthesis_and_deployment(self) -> None:
        shell = WayfarerV910ArchitectsBlock085Shell(seed=17)
        res = shell.run_architects_block085_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-085")
        self.assertEqual(res.base_blocks, 84)
        self.assertEqual(res.active_blocks_after_deploy, 85)
        self.assertEqual(res.m_blocks_live, 1)
        self.assertEqual(res.architect_stages_passed, 4)
        self.assertEqual(res.enclosure_breaches, 0)
        self.assertGreaterEqual(res.min_open_reproducibility, 0.95)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_architects_block085_benchmark()
        r2 = run_architects_block085_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
