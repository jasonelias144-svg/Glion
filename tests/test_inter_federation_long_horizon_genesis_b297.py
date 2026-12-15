"""Unit tests for Brick 297 (Suite 314 / Glion v8.7.0): 50-Epoch Stress-Test & Consensus Block Genesis."""

from __future__ import annotations

import unittest

from sim_env.inter_federation_long_horizon_genesis_b297 import (
    WayfarerV870LongHorizonGenesisShell,
)
from sim_env.inter_federation_long_horizon_genesis_benchmark_b297 import (
    run_long_horizon_genesis_benchmark,
)


class TestLongHorizonGenesisB297(unittest.TestCase):
    def test_50_epoch_stress_and_consensus_block_genesis(self) -> None:
        shell = WayfarerV870LongHorizonGenesisShell(seed=42, num_epochs=50)
        res = shell.run_long_horizon_genesis_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.peer_federations, 3)
        self.assertEqual(res.epochs_simulated, 50)
        self.assertEqual(res.generations_completed, 5)
        self.assertEqual(res.erosion_events, 0)
        self.assertGreaterEqual(res.min_epoch_vitality, 0.85)
        self.assertGreaterEqual(res.min_epoch_reserve, 0.25)
        self.assertGreaterEqual(res.governed_horizon_health, 0.88)
        self.assertGreaterEqual(res.horizon_lift, 0.70)
        self.assertEqual(res.consensus_blocks_ratified, 4)
        self.assertEqual(res.rejected_proposals, 2)
        self.assertEqual(res.unanimous_council_agreement_rate, 1.0)
        self.assertEqual(res.eternity_compatible_rate, 1.0)
        self.assertEqual(
            tuple(b.block_id for b in res.ratified_blocks),
            ("BLOCK-073", "BLOCK-074", "BLOCK-075", "BLOCK-076"),
        )
        self.assertEqual(res.probes_blocked, 4)
        self.assertEqual(res.probes_attempted, 4)
        self.assertTrue(res.horizon_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_long_horizon_genesis_benchmark()
        r2 = run_long_horizon_genesis_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.total_erosion_events, 0)
        self.assertEqual(r1.consensus_blocks_ratified, 4)
        self.assertEqual(r1.unanimous_council_agreement_rate, 1.0)
        self.assertEqual(r1.probe_block_rate, 1.0)
        self.assertEqual(r1.horizon_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
