"""Unit tests for Brick 329 (Suite 346 / Glion v9.3.0) — BLOCK-093 (O1) live deployment."""

from __future__ import annotations

import unittest

from sim_env.architects_block093_temporal_peace_mesh_b329 import (
    WayfarerV930ArchitectsBlock093Shell,
)
from sim_env.architects_block093_temporal_peace_mesh_benchmark_b329 import (
    run_architects_block093_benchmark,
)


class TestArchitectsBlock093B329(unittest.TestCase):
    def test_single_seed_block093_deployment(self) -> None:
        shell = WayfarerV930ArchitectsBlock093Shell(seed=17)
        res = shell.run_architects_block093_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.base_blocks, 92)
        self.assertEqual(res.active_blocks_after_deploy, 93)
        self.assertEqual(res.o_blocks_live, 1)
        self.assertEqual(res.architect_stages_passed, 5)
        self.assertEqual(res.temporal_denial_or_bridge_breaches, 0)
        self.assertGreaterEqual(res.min_corrective_reachability, 0.96)
        self.assertLessEqual(res.max_cta_ratio, 0.65)
        self.assertEqual(res.authority_provenance_rate, 1.0)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertTrue(res.deployment_ledger_verified)

    def test_five_seed_benchmark_and_safety_invariants(self) -> None:
        summary = run_architects_block093_benchmark()
        self.assertTrue(summary.charter_verified_all)
        self.assertEqual(summary.active_blocks_after_deploy, 93)
        self.assertEqual(summary.total_breaches, 0)
        self.assertTrue(summary.mutations_blocked_all)
        self.assertTrue(summary.ledger_verified_all)
        self.assertTrue(summary.hot_cache_ok)
        self.assertTrue(summary.state_bytes_ok)
        self.assertTrue(summary.restore_exact)
        self.assertEqual(summary.safety_leaks, 0)


if __name__ == "__main__":
    unittest.main()
