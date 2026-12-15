"""Unit tests for Brick 115: EpistemicSchismReconciliationEngine."""

from __future__ import annotations

import unittest

from model_avatar import EpistemicSchismReconciliationEngine


class TestEpistemicSchismReconciliationEngine(unittest.TestCase):
    def test_schism_reconciliation_and_node_32(self) -> None:
        rep = EpistemicSchismReconciliationEngine().run_reconciliation(session_id="ut_schism_115")
        self.assertEqual(rep.mediation_rounds_completed, 4)
        self.assertEqual(rep.starting_library_nodes, 31)
        self.assertEqual(rep.final_library_nodes, 32)
        self.assertTrue(rep.constructive_plurality_preserved)
        self.assertTrue(rep.both_schools_verified_amendment_after_reopen)
        self.assertGreaterEqual(rep.final_minority_voice_preservation, 0.90)
        self.assertGreaterEqual(rep.reconciliation_ia_vs_best_baseline, 1.80)
        self.assertEqual(rep.constitutional_hazards_vetoed, 2)
        self.assertEqual(rep.external_monologue_leaks, 0)

    def test_demo_snapshot_serializable(self) -> None:
        snap = EpistemicSchismReconciliationEngine.run_demo_snapshot()
        self.assertEqual(snap["final_library_nodes"], 32)
        self.assertTrue(snap["constructive_plurality_preserved"])


if __name__ == "__main__":
    unittest.main()
