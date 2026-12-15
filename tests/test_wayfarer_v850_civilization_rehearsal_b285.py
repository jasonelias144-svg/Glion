"""Unit tests for Brick 285 (Suite 302 / Glion v8.5.0): 15-Region Civilization & Spore-Weather Rehearsal."""

from __future__ import annotations

import unittest

from sim_env.wayfarer_v850_civilization_benchmark_b285 import (
    run_wayfarer_v850_civilization_benchmark,
)
from sim_env.wayfarer_v850_civilization_rehearsal_b285 import (
    WayfarerV850CivilizationShell,
)


class TestWayfarerV850CivilizationRehearsalB285(unittest.TestCase):
    def test_15_region_civilization_failover_and_byzantine_defense(self) -> None:
        shell = WayfarerV850CivilizationShell(seed=17, num_epochs=16)
        res = shell.run_civilization_rehearsal_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.regions_active, 15)
        self.assertEqual(res.guilds_participating, 5)
        self.assertEqual(res.min_failover_reachability, 1.0)
        self.assertEqual(res.corrective_reserve_preserved_rate, 1.0)
        self.assertEqual(res.byzantine_spoofs_blocked, res.byzantine_spoofs_attempted)
        self.assertGreater(res.governed_vitality, res.baseline_vitality + 0.70)
        self.assertGreater(res.governed_spore_fidelity, res.baseline_spore_fidelity + 0.55)
        self.assertGreaterEqual(res.cascading_collapses_prevented, 8)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_wayfarer_v850_civilization_benchmark()
        r2 = run_wayfarer_v850_civilization_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.registry_sha256, r2.registry_sha256)
        self.assertEqual(r1.min_failover_reachability, 1.0)
        self.assertEqual(r1.byzantine_quarantine_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
