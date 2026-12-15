"""Unit tests for Brick 322 (Suite 339 / Glion v9.2.0 Cycle 5 1,000-Epoch Worldbuilding Genesis)."""

from __future__ import annotations

import unittest

from sim_env.cycle5_1000epoch_worldbuilding_genesis_b322 import (
    EXPANDED_SPECIALIST_GUILDS,
    PROJECT_HISTORY_LI_SHA256,
    WayfarerV920Cycle5WorldbuildingShell,
)
from sim_env.cycle5_1000epoch_worldbuilding_genesis_benchmark_b322 import (
    run_cycle5_1000epoch_benchmark,
)


class TestCycle5WorldbuildingGenesisB322(unittest.TestCase):
    def test_single_seed_1000epoch_genesis_and_restore(self) -> None:
        shell = WayfarerV920Cycle5WorldbuildingShell(seed=17)
        res = shell.run_cycle5_1000epoch_worldbuilding()
        self.assertEqual(res.active_blocks_living, 88)
        self.assertEqual(res.specialist_guilds_active, 8)
        self.assertEqual(res.new_guilds_chartered, 3)
        self.assertEqual(res.project_history_sha256, PROJECT_HISTORY_LI_SHA256)
        self.assertEqual(res.epochs_simulated, 1000)
        self.assertEqual(res.generations_completed, 100)
        self.assertEqual(res.erosion_events, 0)
        self.assertEqual(res.runaway_loop_captures, 0)
        self.assertEqual(res.invasive_species_breaches, 0)
        self.assertEqual(res.consensus_blocks_ratified, 4)
        self.assertEqual(res.rejected_proposals, 2)
        self.assertEqual(res.probes_blocked, 4)
        self.assertTrue(res.cycle5_ledger_verified)
        self.assertTrue(all(not g["unilateral_legislative_power"] for g in EXPANDED_SPECIALIST_GUILDS))

        snap = shell.snapshot_bytes()
        self.assertLessEqual(len(snap), 1024)
        clone = WayfarerV920Cycle5WorldbuildingShell(seed=17)
        clone.restore_from_bytes(snap)
        self.assertEqual(clone.snapshot_bytes(), snap)

    def test_five_seed_determinism(self) -> None:
        s1 = run_cycle5_1000epoch_benchmark()
        s2 = run_cycle5_1000epoch_benchmark()
        self.assertEqual(s1.benchmark_sha256, s2.benchmark_sha256)
        self.assertEqual(s1.total_epochs_across_seeds, 5000)
        self.assertEqual(s1.safety_leaks, 0)
        self.assertTrue(s1.restore_exact)
        self.assertGreaterEqual(s1.mean_population_growth_ratio, 2.8)


if __name__ == "__main__":
    unittest.main()
