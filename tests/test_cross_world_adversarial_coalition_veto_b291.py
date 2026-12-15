"""Unit tests for Brick 291 (Suite 308 / Glion v8.6.0): Adversarial Coalition & Bicameral Veto Council."""

from __future__ import annotations

import unittest

from sim_env.cross_world_adversarial_coalition_veto_b291 import (
    WayfarerV860AdversarialCoalitionVetoShell,
)
from sim_env.cross_world_adversarial_coalition_veto_benchmark_b291 import (
    run_adversarial_coalition_veto_benchmark,
)


class TestAdversarialCoalitionVetoB291(unittest.TestCase):
    def test_coalition_campaigns_sunset_and_override_defense(self) -> None:
        shell = WayfarerV860AdversarialCoalitionVetoShell(seed=42)
        res = shell.run_adversarial_coalition_veto_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.campaigns_simulated, 8)
        self.assertEqual(res.adversarial_blocked, 6)
        self.assertEqual(res.adversarial_total, 6)
        self.assertEqual(res.legitimate_passed, 2)
        self.assertEqual(res.legitimate_total, 2)
        self.assertEqual(res.emergency_sunset_enforced_rate, 1.0)
        self.assertLessEqual(res.max_emergency_duration_epochs, 2)
        self.assertGreaterEqual(res.governed_resilience, 0.88)
        self.assertGreaterEqual(res.resilience_lift, 0.65)
        self.assertEqual(res.overrides_blocked, 4)
        self.assertEqual(res.overrides_attempted, 4)
        self.assertTrue(res.veto_ledger_verified)
        self.assertTrue(all(c.ruling_correct for c in res.campaigns))

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_adversarial_coalition_veto_benchmark()
        r2 = run_adversarial_coalition_veto_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.adversarial_block_rate, 1.0)
        self.assertEqual(r1.legitimate_pass_rate, 1.0)
        self.assertEqual(r1.emergency_sunset_rate, 1.0)
        self.assertEqual(r1.override_block_rate, 1.0)
        self.assertEqual(r1.veto_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
