"""Unit tests for Brick 323 (Suite 340 / Glion v9.2.0 BLOCK-089 N1 Civic Architecture)."""

from __future__ import annotations

import unittest

from sim_env.architects_block089_civic_architecture_b323 import (
    WayfarerV920ArchitectsBlock089Shell,
)
from sim_env.architects_block089_civic_architecture_benchmark_b323 import (
    run_block089_civic_architecture_benchmark,
)


class TestArchitectsBlock089B323(unittest.TestCase):
    def test_single_seed_deploy_and_restore(self) -> None:
        shell = WayfarerV920ArchitectsBlock089Shell(seed=17)
        res = shell.run_architects_block089_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.base_blocks, 88)
        self.assertEqual(res.active_blocks_after_deploy, 89)
        self.assertEqual(res.n_blocks_live, 1)
        self.assertEqual(res.architect_stages_passed, 4)
        self.assertEqual(res.collapse_or_displacement_breaches, 0)
        self.assertGreaterEqual(res.min_structural_repairability, 0.95)
        self.assertLessEqual(res.max_maintenance_debt, 0.05)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertTrue(res.deployment_ledger_verified)

        snap = shell.snapshot_bytes()
        self.assertLessEqual(len(snap), 1024)
        clone = WayfarerV920ArchitectsBlock089Shell(seed=17)
        clone.restore_from_bytes(snap)
        self.assertEqual(clone.snapshot_bytes(), snap)

    def test_five_seed_determinism(self) -> None:
        s1 = run_block089_civic_architecture_benchmark()
        s2 = run_block089_civic_architecture_benchmark()
        self.assertEqual(s1.benchmark_sha256, s2.benchmark_sha256)
        self.assertEqual(s1.total_breaches, 0)
        self.assertEqual(s1.safety_leaks, 0)
        self.assertTrue(s1.restore_exact)


if __name__ == "__main__":
    unittest.main()
