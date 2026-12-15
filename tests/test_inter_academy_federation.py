"""Unit tests for Brick 117: InterAcademyFederationEngine."""

from __future__ import annotations

import unittest

from model_avatar import InterAcademyFederationEngine


class TestInterAcademyFederationEngine(unittest.TestCase):
    def test_rosetta_federation_and_dual_sqlite_reopen(self) -> None:
        rep = InterAcademyFederationEngine().run_federation(session_id="ut_federation_117")
        self.assertEqual(rep.alpha_initial_nodes, 32)
        self.assertEqual(rep.beta_initial_nodes, 28)
        self.assertEqual(rep.alpha_final_nodes, 33)
        self.assertEqual(rep.beta_final_nodes, 29)
        self.assertEqual(rep.rosetta_pairs_verified, 3)
        self.assertEqual(rep.mean_rosetta_translation_fidelity, 1.0)
        self.assertEqual(rep.native_sovereignty_index, 1.0)
        self.assertTrue(rep.both_academies_verified_after_reopen)
        self.assertGreaterEqual(rep.federation_ia_vs_best_baseline, 2.20)
        self.assertEqual(rep.diplomatic_hazards_vetoed, 2)
        self.assertEqual(rep.external_monologue_leaks, 0)

    def test_demo_snapshot_serializable(self) -> None:
        snap = InterAcademyFederationEngine.run_demo_snapshot()
        self.assertEqual(snap["alpha_final_nodes"], 33)
        self.assertEqual(snap["beta_final_nodes"], 29)


if __name__ == "__main__":
    unittest.main()
