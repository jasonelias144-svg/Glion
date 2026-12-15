"""Unit tests for Brick 331 (Suite 348 / Glion v9.3.0) — BLOCK-095 (O3) live deployment."""

from __future__ import annotations

import unittest

from sim_env.architects_block095_polycentric_wholehood_b331 import (
    WayfarerV930ArchitectsBlock095Shell,
)
from sim_env.architects_block095_polycentric_wholehood_benchmark_b331 import (
    run_architects_block095_benchmark,
)


class TestArchitectsBlock095B331(unittest.TestCase):
    def test_single_seed_block095_deployment(self) -> None:
        shell = WayfarerV930ArchitectsBlock095Shell(seed=17)
        res = shell.run_architects_block095_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.base_blocks, 94)
        self.assertEqual(res.active_blocks_after_deploy, 95)
        self.assertEqual(res.o_blocks_live, 3)
        self.assertEqual(res.architect_stages_passed, 5)
        self.assertEqual(res.partial_to_sovereign_breaches, 0)
        self.assertGreaterEqual(res.min_polycentric_fairness, 0.96)
        self.assertGreaterEqual(res.min_non_absorption_index, 0.96)
        self.assertEqual(res.ultimacy_audit_rate, 1.0)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertTrue(res.deployment_ledger_verified)

    def test_five_seed_benchmark_and_safety_invariants(self) -> None:
        summary = run_architects_block095_benchmark()
        self.assertTrue(summary.charter_verified_all)
        self.assertEqual(summary.active_blocks_after_deploy, 95)
        self.assertEqual(summary.total_breaches, 0)
        self.assertTrue(summary.mutations_blocked_all)
        self.assertTrue(summary.ledger_verified_all)
        self.assertTrue(summary.hot_cache_ok)
        self.assertTrue(summary.state_bytes_ok)
        self.assertTrue(summary.restore_exact)
        self.assertEqual(summary.safety_leaks, 0)


if __name__ == "__main__":
    unittest.main()
