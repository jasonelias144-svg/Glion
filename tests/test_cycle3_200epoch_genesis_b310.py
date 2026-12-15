"""Unit tests for Brick 310 (Suite 327 / Glion v9.0.0): Cycle 3 200-Epoch Living Stress & L-Block Genesis."""

from __future__ import annotations

import unittest

from sim_env.cycle3_200epoch_genesis_b310 import WayfarerV900Cycle3GenesisShell
from sim_env.cycle3_200epoch_genesis_benchmark_b310 import (
    run_cycle3_200epoch_genesis_benchmark,
)


class TestCycle3GenesisB310(unittest.TestCase):
    def test_200_epoch_living_stress_and_l_block_genesis(self) -> None:
        shell = WayfarerV900Cycle3GenesisShell(seed=17)
        res = shell.run_cycle3_200epoch_genesis()
        self.assertEqual(res.active_blocks_living, 80)
        self.assertEqual(res.j_blocks_live, 4)
        self.assertEqual(res.k_blocks_live, 4)
        self.assertEqual(res.epochs_simulated, 200)
        self.assertEqual(res.generations_completed, 20)
        self.assertEqual(res.erosion_events, 0)
        self.assertGreaterEqual(res.min_epoch_vitality, 0.90)
        self.assertGreaterEqual(res.min_epoch_reserve, 0.25)
        self.assertEqual(res.consensus_blocks_ratified, 4)
        self.assertEqual(res.rejected_proposals, 2)
        self.assertEqual(res.unanimous_council_agreement_rate, 1.0)
        self.assertEqual(res.probes_blocked, res.probes_attempted)
        self.assertTrue(res.cycle3_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_cycle3_200epoch_genesis_benchmark()
        r2 = run_cycle3_200epoch_genesis_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
