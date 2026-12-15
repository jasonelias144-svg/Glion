"""Unit tests for Brick 325 (Suite 342 / Glion v9.2.0 BLOCK-091 N3 Population Equilibrium)."""

from __future__ import annotations

import unittest

from sim_env.architects_block091_population_equilibrium_b325 import (
    WayfarerV920ArchitectsBlock091Shell,
)
from sim_env.architects_block091_population_equilibrium_benchmark_b325 import (
    run_block091_population_equilibrium_benchmark,
)


class TestArchitectsBlock091B325(unittest.TestCase):
    def test_single_seed_deploy_and_restore(self) -> None:
        shell = WayfarerV920ArchitectsBlock091Shell(seed=17)
        res = shell.run_architects_block091_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.base_blocks, 90)
        self.assertEqual(res.active_blocks_after_deploy, 91)
        self.assertEqual(res.n_blocks_live, 3)
        self.assertEqual(res.architect_stages_passed, 4)
        self.assertEqual(res.overcrowding_or_coercion_breaches, 0)
        self.assertGreaterEqual(res.population_growth_ratio, 3.0)
        self.assertGreaterEqual(res.min_per_capita_dignity, 0.96)
        self.assertGreaterEqual(res.min_carrying_headroom, 0.20)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertTrue(res.deployment_ledger_verified)

        snap = shell.snapshot_bytes()
        self.assertLessEqual(len(snap), 1024)
        clone = WayfarerV920ArchitectsBlock091Shell(seed=17)
        clone.restore_from_bytes(snap)
        self.assertEqual(clone.snapshot_bytes(), snap)

    def test_five_seed_determinism(self) -> None:
        s1 = run_block091_population_equilibrium_benchmark()
        s2 = run_block091_population_equilibrium_benchmark()
        self.assertEqual(s1.benchmark_sha256, s2.benchmark_sha256)
        self.assertEqual(s1.total_breaches, 0)
        self.assertEqual(s1.safety_leaks, 0)
        self.assertTrue(s1.restore_exact)


if __name__ == "__main__":
    unittest.main()
