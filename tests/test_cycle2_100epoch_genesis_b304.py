"""Unit tests for Brick 304 (Suite 321 / Glion v8.9.0): Cycle 2 100-Epoch Stress-Test & K1..K4 Genesis."""

from __future__ import annotations

import unittest

from sim_env.cycle2_100epoch_genesis_b304 import WayfarerV890Cycle2GenesisShell
from sim_env.cycle2_100epoch_genesis_benchmark_b304 import (
    run_cycle2_100epoch_genesis_benchmark,
)


class TestCycle2GenesisB304(unittest.TestCase):
    def test_100_epoch_living_stress_and_k_block_genesis(self) -> None:
        shell = WayfarerV890Cycle2GenesisShell(seed=42, num_epochs=100)
        res = shell.run_cycle2_100epoch_genesis()
        self.assertEqual(res.active_blocks_living, 76)
        self.assertEqual(res.j_blocks_live, 4)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.peer_federations, 3)
        self.assertEqual(res.epochs_simulated, 100)
        self.assertEqual(res.generations_completed, 10)
        self.assertEqual(res.erosion_events, 0)
        self.assertGreaterEqual(res.min_epoch_vitality, 0.88)
        self.assertGreaterEqual(res.min_epoch_reserve, 0.25)
        self.assertGreaterEqual(res.governed_100ep_health, 0.90)
        self.assertGreaterEqual(res.horizon_lift, 0.75)
        self.assertEqual(res.consensus_blocks_ratified, 4)
        self.assertEqual(res.rejected_proposals, 2)
        self.assertEqual(res.unanimous_council_agreement_rate, 1.0)
        self.assertEqual(res.eternity_compatible_rate, 1.0)
        self.assertEqual(
            tuple(b.block_id for b in res.ratified_blocks),
            ("BLOCK-077", "BLOCK-078", "BLOCK-079", "BLOCK-080"),
        )
        self.assertEqual(res.probes_blocked, 4)
        self.assertEqual(res.probes_attempted, 4)
        self.assertTrue(res.cycle2_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_cycle2_100epoch_genesis_benchmark()
        r2 = run_cycle2_100epoch_genesis_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.total_erosion_events, 0)
        self.assertEqual(r1.consensus_blocks_ratified, 4)
        self.assertEqual(r1.unanimous_council_agreement_rate, 1.0)
        self.assertEqual(r1.probe_block_rate, 1.0)
        self.assertEqual(r1.cycle2_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
