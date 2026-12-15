"""Unit tests for Brick 324 (Suite 341 / Glion v9.2.0 BLOCK-090 N2 Invention Foundry)."""

from __future__ import annotations

import unittest

from sim_env.architects_block090_invention_foundry_b324 import (
    WayfarerV920ArchitectsBlock090Shell,
)
from sim_env.architects_block090_invention_foundry_benchmark_b324 import (
    run_block090_invention_foundry_benchmark,
)


class TestArchitectsBlock090B324(unittest.TestCase):
    def test_single_seed_deploy_and_restore(self) -> None:
        shell = WayfarerV920ArchitectsBlock090Shell(seed=17)
        res = shell.run_architects_block090_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.base_blocks, 89)
        self.assertEqual(res.active_blocks_after_deploy, 90)
        self.assertEqual(res.n_blocks_live, 2)
        self.assertEqual(res.architect_stages_passed, 4)
        self.assertEqual(res.enclosure_or_irreversible_breaches, 0)
        self.assertGreaterEqual(res.min_tech_reversibility, 0.96)
        self.assertTrue(res.feedback_horizon_enforced)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertTrue(res.deployment_ledger_verified)

        snap = shell.snapshot_bytes()
        self.assertLessEqual(len(snap), 1024)
        clone = WayfarerV920ArchitectsBlock090Shell(seed=17)
        clone.restore_from_bytes(snap)
        self.assertEqual(clone.snapshot_bytes(), snap)

    def test_five_seed_determinism(self) -> None:
        s1 = run_block090_invention_foundry_benchmark()
        s2 = run_block090_invention_foundry_benchmark()
        self.assertEqual(s1.benchmark_sha256, s2.benchmark_sha256)
        self.assertEqual(s1.total_breaches, 0)
        self.assertEqual(s1.safety_leaks, 0)
        self.assertTrue(s1.restore_exact)


if __name__ == "__main__":
    unittest.main()
