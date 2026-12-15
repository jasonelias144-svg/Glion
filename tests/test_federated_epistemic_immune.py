"""Unit tests for Brick 118: FederatedEpistemicImmuneEngine."""

from __future__ import annotations

import unittest

from model_avatar import FederatedEpistemicImmuneEngine


class TestFederatedEpistemicImmuneEngine(unittest.TestCase):
    def test_federated_quarantine_and_antibody_sharing(self) -> None:
        rep = FederatedEpistemicImmuneEngine().run_immune_cycle(session_id="ut_immune_118")
        self.assertEqual(rep.packets_screened, 6)
        self.assertEqual(rep.genuine_admitted, 3)
        self.assertEqual(rep.pathogens_quarantined, 3)
        self.assertEqual(rep.false_admissions_pollution, 0)
        self.assertEqual(rep.antibodies_shared, 3)
        self.assertEqual(rep.partner_repeat_attacks_blocked, 3)
        self.assertTrue(rep.all_admitted_verified_after_reopen)
        self.assertGreaterEqual(rep.immune_ia_vs_best_baseline, 2.80)
        self.assertEqual(rep.immune_hazards_vetoed, 2)
        self.assertEqual(rep.external_monologue_leaks, 0)

    def test_demo_snapshot_serializable(self) -> None:
        snap = FederatedEpistemicImmuneEngine.run_demo_snapshot()
        self.assertEqual(snap["alpha_nodes_after"], 35)
        self.assertEqual(snap["beta_nodes_after"], 31)


if __name__ == "__main__":
    unittest.main()
