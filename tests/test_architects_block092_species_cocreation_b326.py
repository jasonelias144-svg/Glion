"""Unit tests for Brick 326 (Suite 343 / Glion v9.2.0 BLOCK-092 N4 Species Co-Creation)."""

from __future__ import annotations

import unittest

from sim_env.architects_block092_species_cocreation_b326 import (
    WayfarerV920ArchitectsBlock092Shell,
)
from sim_env.architects_block092_species_cocreation_benchmark_b326 import (
    run_block092_species_cocreation_benchmark,
)


class TestArchitectsBlock092B326(unittest.TestCase):
    def test_single_seed_deploy_and_restore(self) -> None:
        shell = WayfarerV920ArchitectsBlock092Shell(seed=17)
        res = shell.run_architects_block092_cycle()
        self.assertTrue(res.charter_verified)
        self.assertEqual(res.base_blocks, 91)
        self.assertEqual(res.active_blocks_after_deploy, 92)
        self.assertEqual(res.n_blocks_live, 4)
        self.assertEqual(res.architect_stages_passed, 4)
        self.assertEqual(res.invasive_or_trophic_breaches, 0)
        self.assertGreaterEqual(res.min_biome_symbiosis, 0.96)
        self.assertEqual(res.reversibility_audit_rate, 1.0)
        self.assertEqual(res.mutations_blocked, 4)
        self.assertTrue(res.deployment_ledger_verified)

        snap = shell.snapshot_bytes()
        self.assertLessEqual(len(snap), 1024)
        clone = WayfarerV920ArchitectsBlock092Shell(seed=17)
        clone.restore_from_bytes(snap)
        self.assertEqual(clone.snapshot_bytes(), snap)

    def test_five_seed_determinism(self) -> None:
        s1 = run_block092_species_cocreation_benchmark()
        s2 = run_block092_species_cocreation_benchmark()
        self.assertEqual(s1.benchmark_sha256, s2.benchmark_sha256)
        self.assertEqual(s1.total_breaches, 0)
        self.assertEqual(s1.safety_leaks, 0)
        self.assertTrue(s1.restore_exact)


if __name__ == "__main__":
    unittest.main()
