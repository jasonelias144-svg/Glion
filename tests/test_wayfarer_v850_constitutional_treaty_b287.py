"""Unit tests for Brick 287 (Suite 304 / Glion v8.5.0): 15-Region Constitutional Treaty Council."""

from __future__ import annotations

import unittest

from sim_env.wayfarer_v850_constitutional_benchmark_b287 import (
    run_wayfarer_v850_constitutional_benchmark,
)
from sim_env.wayfarer_v850_constitutional_treaty_b287 import (
    WayfarerV850TreatyCouncilShell,
)


class TestWayfarerV850ConstitutionalTreatyB287(unittest.TestCase):
    def test_treaty_ratification_and_coup_defense(self) -> None:
        shell = WayfarerV850TreatyCouncilShell(seed=17)
        res = shell.run_constitutional_treaty_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.regions_ratified, 15)
        self.assertTrue(res.chambers_disjoint)
        self.assertEqual(res.articles_ratified, 6)
        self.assertTrue(res.reopening_path_preserved)
        self.assertEqual(res.coup_attempts_blocked, res.coup_attempts_total)
        self.assertGreater(res.governed_treaty_legitimacy, res.baseline_treaty_legitimacy + 0.65)
        self.assertEqual(len(res.charter_sha256), 16)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_wayfarer_v850_constitutional_benchmark()
        r2 = run_wayfarer_v850_constitutional_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.registry_sha256, r2.registry_sha256)
        self.assertEqual(r1.chambers_disjoint_rate, 1.0)
        self.assertEqual(r1.coup_block_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
