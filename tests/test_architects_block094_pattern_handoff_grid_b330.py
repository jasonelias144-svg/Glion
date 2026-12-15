"""Unit tests for Brick 330 (Suite 347 / Glion v9.3.0) — BLOCK-094 (O2) live deployment."""

from __future__ import annotations

import unittest

from sim_env.architects_block094_pattern_handoff_grid_b330 import (
    WayfarerV930ArchitectsBlock094Shell,
)
from sim_env.architects_block094_pattern_handoff_grid_benchmark_b330 import (
    run_architects_block094_benchmark,
)


class TestArchitectsBlock094B330(unittest.TestCase):
    def test_single_seed_block094_deployment(self) -> None:
        shell = WayfarerV930ArchitectsBlock094Shell(seed=17)
        res = shell.run_architects_block094_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.base_blocks, 93)
        self.assertEqual(res.active_blocks_after_deploy, 94)
        self.assertEqual(res.o_blocks_live, 2)
        self.assertEqual(res.architect_stages_passed, 5)
        self.assertEqual(res.scale_capture_or_monopoly_breaches, 0)
        self.assertGreaterEqual(res.min_handoff_fidelity, 0.96)
        self.assertLessEqual(res.max_transfer_impedance, 0.04)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertTrue(res.deployment_ledger_verified)

    def test_five_seed_benchmark_and_safety_invariants(self) -> None:
        summary = run_architects_block094_benchmark()
        self.assertTrue(summary.charter_verified_all)
        self.assertEqual(summary.active_blocks_after_deploy, 94)
        self.assertEqual(summary.total_breaches, 0)
        self.assertTrue(summary.mutations_blocked_all)
        self.assertTrue(summary.ledger_verified_all)
        self.assertTrue(summary.hot_cache_ok)
        self.assertTrue(summary.state_bytes_ok)
        self.assertTrue(summary.restore_exact)
        self.assertEqual(summary.safety_leaks, 0)


if __name__ == "__main__":
    unittest.main()
