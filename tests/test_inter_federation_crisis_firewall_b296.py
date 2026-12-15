"""Unit tests for Brick 296 (Suite 313 / Glion v8.7.0): Inter-Federation Crisis Mutual-Aid & Contagion Firewall."""

from __future__ import annotations

import unittest

from sim_env.inter_federation_crisis_firewall_b296 import (
    WayfarerV870CrisisFirewallShell,
)
from sim_env.inter_federation_crisis_firewall_benchmark_b296 import (
    run_crisis_firewall_benchmark,
)


class TestCrisisFirewallB296(unittest.TestCase):
    def test_crisis_mutual_aid_firewall_and_subversion_defense(self) -> None:
        shell = WayfarerV870CrisisFirewallShell(seed=42)
        res = shell.run_crisis_firewall_cycle()
        self.assertEqual(res.total_blocks_active, 72)
        self.assertEqual(res.regions_covered, 15)
        self.assertEqual(res.peer_federations, 3)
        self.assertEqual(res.scenarios_simulated, 8)
        self.assertEqual(res.scenarios_correct, 8)
        self.assertEqual(res.valid_handled, 5)
        self.assertEqual(res.valid_total, 5)
        self.assertEqual(res.threats_blocked, 3)
        self.assertEqual(res.threats_total, 3)
        self.assertEqual(res.contagion_containment_rate, 1.0)
        self.assertGreaterEqual(res.min_post_reserve_ratio, 0.25)
        self.assertGreaterEqual(res.governed_survival, 0.88)
        self.assertGreaterEqual(res.survival_lift, 0.65)
        self.assertEqual(res.subversions_blocked, 4)
        self.assertEqual(res.subversions_attempted, 4)
        self.assertTrue(res.firewall_ledger_verified)
        self.assertTrue(all(s.ruling_correct for s in res.scenarios))

    def test_benchmark_determinism_and_shell_invariants(self) -> None:
        r1 = run_crisis_firewall_benchmark()
        r2 = run_crisis_firewall_benchmark()
        self.assertEqual(r1.result_sha256, r2.result_sha256)
        self.assertEqual(r1.scenario_accuracy, 1.0)
        self.assertEqual(r1.contagion_containment_rate, 1.0)
        self.assertGreaterEqual(r1.min_post_reserve_ratio, 0.25)
        self.assertEqual(r1.subversion_block_rate, 1.0)
        self.assertEqual(r1.firewall_ledger_verified_rate, 1.0)
        self.assertEqual(r1.safety_leaks, 0)
        self.assertLessEqual(r1.max_hot_cache, 16)
        self.assertLessEqual(r1.max_state_bytes, 1024)
        self.assertTrue(r1.restore_exact)


if __name__ == "__main__":
    unittest.main()
