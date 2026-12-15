"""Unit tests for Brick 120 Milestone: LivingCivilizationEpochEngine."""

from __future__ import annotations

import unittest

from model_avatar import LivingCivilizationEpochEngine


class TestLivingCivilizationEpochEngine(unittest.TestCase):
    def test_compound_three_front_crisis_resilience(self) -> None:
        rep = LivingCivilizationEpochEngine().run_civilization_epoch(session_id="ut_civ_120")
        self.assertEqual(rep.pillars_verified, 5)
        self.assertEqual(rep.shocks_survived, 3)
        self.assertEqual(rep.archival_nodes_before_fault, 35)
        self.assertEqual(rep.archival_nodes_after_failover, 35)
        self.assertTrue(rep.archival_checksum_restored)
        self.assertTrue(rep.archival_failover_zoom_verified)
        self.assertGreaterEqual(rep.civilizational_resilience_r, 0.96)
        self.assertGreaterEqual(rep.civilization_ia_vs_best_baseline, 2.00)
        self.assertEqual(rep.crisis_panic_hazards_vetoed, 2)
        self.assertEqual(rep.external_monologue_leaks, 0)

    def test_demo_snapshot_serializable(self) -> None:
        snap = LivingCivilizationEpochEngine.run_demo_snapshot()
        self.assertEqual(snap["shocks_survived"], 3)
        self.assertTrue(snap["archival_checksum_restored"])


if __name__ == "__main__":
    unittest.main()
