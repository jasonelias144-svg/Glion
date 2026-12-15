"""Unit tests for Brick 311 (Suite 328 / Glion v9.0.0): Civic Systems Architects BLOCK-081 DeepTimeSubstrateAgnosticArchive."""

from __future__ import annotations

import unittest

from sim_env.coding_gym_block081_deeptime_archive_b311 import (
    WayfarerV900ArchitectsBlock081Shell,
)
from sim_env.coding_gym_block081_deeptime_archive_benchmark_b311 import (
    run_architects_block081_benchmark,
)


class TestArchitectsBlock081B311(unittest.TestCase):
    def test_guild_self_naming_and_block081_l1_deployment(self) -> None:
        shell = WayfarerV900ArchitectsBlock081Shell(seed=17)
        res = shell.run_architects_block081_cycle()
        self.assertEqual(res.guild_name, "Civic Systems Architects")
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.block_id, "BLOCK-081")
        self.assertEqual(res.base_blocks, 80)
        self.assertEqual(res.active_blocks_after_deploy, 81)
        self.assertEqual(res.l_blocks_live, 1)
        self.assertEqual(res.architect_stages_passed, 4)
        self.assertEqual(res.bit_rot_events, 0)
        self.assertGreaterEqual(res.min_heterogeneous_substrates, 3)
        self.assertGreaterEqual(res.min_cryptographic_readability, 0.95)
        self.assertEqual(res.mutations_blocked, res.mutations_attempted)
        self.assertTrue(res.deployment_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_architects_block081_benchmark()
        r2 = run_architects_block081_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
