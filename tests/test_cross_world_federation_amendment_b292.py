"""Unit tests for Brick 292 (Suite 309 / Glion v8.6.0): Federation Admission, Amendment & Peaceful Exit Council."""

from __future__ import annotations

import unittest

from sim_env.cross_world_federation_amendment_b292 import (
    WayfarerV860FederationAmendmentShell,
)
from sim_env.cross_world_federation_amendment_benchmark_b292 import (
    run_federation_amendment_benchmark,
)


class TestFederationAmendmentB292(unittest.TestCase):
    def test_admission_eternity_clauses_and_peaceful_exit(self) -> None:
        shell = WayfarerV860FederationAmendmentShell(seed=42)
        res = shell.run_federation_amendment_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.proceedings_simulated, 8)
        self.assertEqual(res.proceedings_correct, 8)
        self.assertEqual(res.valid_granted, 3)
        self.assertEqual(res.valid_total, 3)
        self.assertEqual(res.invalid_rejected, 5)
        self.assertEqual(res.invalid_total, 5)
        self.assertEqual(res.eternity_shield_rate, 1.0)
        self.assertEqual(res.peaceful_exit_standing_rate, 1.0)
        self.assertGreaterEqual(res.governed_durability, 0.88)
        self.assertGreaterEqual(res.durability_lift, 0.65)
        self.assertEqual(res.attacks_blocked, 4)
        self.assertEqual(res.attacks_attempted, 4)
        self.assertTrue(res.charter_ledger_verified)
        self.assertTrue(all(p.ruling_correct for p in res.proceedings))

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_federation_amendment_benchmark()
        r2 = run_federation_amendment_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.proceeding_accuracy, 1.0)
        self.assertEqual(r1.eternity_shield_rate, 1.0)
        self.assertEqual(r1.peaceful_exit_standing_rate, 1.0)
        self.assertEqual(r1.attack_block_rate, 1.0)
        self.assertEqual(r1.charter_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
