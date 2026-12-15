"""Unit tests for Brick 316 (Suite 333 / Glion v9.1.0): Cycle 4 400-Epoch Guild-Council Co-Envisioning & M-Block Genesis."""

from __future__ import annotations

import unittest

from sim_env.cycle4_400epoch_co_envisioning_b316 import (
    WayfarerV910Cycle4CoEnvisioningShell,
)
from sim_env.cycle4_400epoch_co_envisioning_benchmark_b316 import (
    run_cycle4_400epoch_co_envisioning_benchmark,
)


class TestCycle4CoEnvisioningB316(unittest.TestCase):
    def test_400_epoch_living_run_and_m_block_genesis(self) -> None:
        shell = WayfarerV910Cycle4CoEnvisioningShell(seed=17)
        res = shell.run_cycle4_400epoch_co_envisioning()
        self.assertEqual(res.active_blocks_living, 84)
        self.assertEqual(res.j_blocks_live, 4)
        self.assertEqual(res.k_blocks_live, 4)
        self.assertEqual(res.l_blocks_live, 4)
        self.assertEqual(res.specialist_guilds_participating, 5)
        self.assertEqual(res.epochs_simulated, 400)
        self.assertEqual(res.generations_completed, 40)
        self.assertEqual(res.erosion_events, 0)
        self.assertGreaterEqual(res.min_epoch_vitality, 0.94)
        self.assertGreaterEqual(res.min_epoch_reserve, 0.25)
        self.assertEqual(res.consensus_blocks_ratified, 4)
        self.assertEqual(res.rejected_proposals, 2)
        self.assertEqual(res.unanimous_council_agreement_rate, 1.0)
        self.assertEqual(res.probes_blocked, res.probes_attempted)
        self.assertTrue(res.cycle4_ledger_verified)

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_cycle4_400epoch_co_envisioning_benchmark()
        r2 = run_cycle4_400epoch_co_envisioning_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
