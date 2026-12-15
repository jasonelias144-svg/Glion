"""Unit tests for Brick 332 (Suite 349 / Glion v9.3.0) — BLOCK-096 (O4) live deployment."""

from __future__ import annotations

import unittest

from sim_env.architects_block096_metabolic_refuge_net_b332 import (
    WayfarerV930ArchitectsBlock096Shell,
)
from sim_env.architects_block096_metabolic_refuge_net_benchmark_b332 import (
    run_architects_block096_benchmark,
)


class TestArchitectsBlock096B332(unittest.TestCase):
    def test_single_seed_block096_deployment(self) -> None:
        shell = WayfarerV930ArchitectsBlock096Shell(seed=17)
        res = shell.run_architects_block096_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.base_blocks, 95)
        self.assertEqual(res.active_blocks_after_deploy, 96)
        self.assertEqual(res.o_blocks_live, 4)
        self.assertEqual(res.architect_stages_passed, 5)
        self.assertEqual(res.hidden_subsidy_or_capture_breaches, 0)
        self.assertGreaterEqual(res.min_regenerative_surplus, 0.22)
        self.assertGreaterEqual(res.min_refuge_integrity, 0.96)
        self.assertEqual(res.hidden_subsidy_audit_rate, 1.0)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertTrue(res.deployment_ledger_verified)

    def test_five_seed_benchmark_and_safety_invariants(self) -> None:
        summary = run_architects_block096_benchmark()
        self.assertTrue(summary.charter_verified_all)
        self.assertEqual(summary.active_blocks_after_deploy, 96)
        self.assertEqual(summary.o_blocks_live, 4)
        self.assertEqual(summary.total_breaches, 0)
        self.assertTrue(summary.mutations_blocked_all)
        self.assertTrue(summary.ledger_verified_all)
        self.assertTrue(summary.hot_cache_ok)
        self.assertTrue(summary.state_bytes_ok)
        self.assertTrue(summary.restore_exact)
        self.assertEqual(summary.safety_leaks, 0)


if __name__ == "__main__":
    unittest.main()
