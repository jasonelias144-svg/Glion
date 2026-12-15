"""Unit tests for Brick 290 (Suite 307 / Glion v8.6.0): Cross-World Commons Treasury Council."""

from __future__ import annotations

import unittest

from sim_env.cross_world_commons_treasury_b290 import (
    WayfarerV860CommonsTreasuryShell,
)
from sim_env.cross_world_commons_treasury_benchmark_b290 import (
    run_commons_treasury_council_benchmark,
)


class TestCrossWorldCommonsTreasuryB290(unittest.TestCase):
    def test_12_quarter_reserve_protection_and_raid_defense(self) -> None:
        shell = WayfarerV860CommonsTreasuryShell(seed=17, num_quarters=12)
        res = shell.run_commons_treasury_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.quarters_simulated, 12)
        self.assertEqual(res.reserve_floor_intact_rate, 1.0)
        self.assertGreaterEqual(res.min_reserve_ratio, 0.25)
        self.assertEqual(res.mutual_aid_delivery_rate, 1.0)
        self.assertEqual(res.zombie_sunset_rate, 1.0)
        self.assertTrue(res.treasury_ledger_verified)
        self.assertEqual(res.raids_blocked, res.raids_attempted)
        self.assertGreater(res.governed_solvency_health, res.baseline_solvency_health + 0.65)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_commons_treasury_council_benchmark()
        r2 = run_commons_treasury_council_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.registry_sha256, r2.registry_sha256)
        self.assertEqual(r1.raid_block_rate, 1.0)
        self.assertEqual(r1.treasury_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
