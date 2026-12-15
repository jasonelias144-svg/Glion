"""Unit tests for Brick 284 (Suite 301 / Glion v8.5.0): Wayfarer 15-Region Archipelago Docking."""

from __future__ import annotations

import unittest

from sim_env.wayfarer_v850_archipelago_benchmark_b284 import (
    run_wayfarer_v850_archipelago_benchmark,
)
from sim_env.wayfarer_v850_archipelago_docker_b284 import (
    WayfarerV850ArchipelagoShell,
)


class TestWayfarerV850ArchipelagoDockingB284(unittest.TestCase):
    def test_15_region_docking_and_adversarial_rejection(self) -> None:
        shell = WayfarerV850ArchipelagoShell(seed=17)
        res = shell.run_archipelago_docking_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.baseline_regions, 11)
        self.assertEqual(res.docked_new_worlds, 4)
        self.assertEqual(res.total_regions_after_dock, 15)
        self.assertEqual(res.all_pairs_reachability, 1.0)
        self.assertTrue(res.roundtrip_home_ok)
        self.assertEqual(res.adversarial_docks_blocked, res.adversarial_docks_attempted)
        self.assertGreater(res.governed_expedition_fitness, res.baseline_expedition_fitness + 0.60)
        self.assertEqual(res.inhabitant_survival_rate, 1.0)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_wayfarer_v850_archipelago_benchmark()
        r2 = run_wayfarer_v850_archipelago_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.registry_sha256, r2.registry_sha256)
        self.assertEqual(r1.total_regions_after_dock, 15)
        self.assertEqual(r1.all_pairs_reachability, 1.0)
        self.assertEqual(r1.adversarial_dock_block_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
