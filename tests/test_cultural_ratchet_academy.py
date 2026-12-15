"""Unit tests for Brick 114: CulturalRatchetAcademyEngine."""

from __future__ import annotations

import unittest

from model_avatar import CulturalRatchetAcademyEngine


class TestCulturalRatchetAcademyEngine(unittest.TestCase):
    def test_four_generation_ratchet_and_reverse_mentoring(self) -> None:
        rep = CulturalRatchetAcademyEngine().run_academy(session_id="ut_ratchet_114")
        self.assertEqual(rep.generations_completed, 4)
        self.assertEqual(rep.starting_library_nodes, 28)
        self.assertEqual(rep.final_library_nodes, 31)
        self.assertTrue(rep.strict_monotonic_ratchet)
        self.assertTrue(rep.all_generations_zoom_verified_after_reopen)
        self.assertEqual(rep.reverse_mentoring_sessions, 3)
        self.assertGreater(rep.mean_elder_reverse_uplift, 0.015)
        self.assertGreaterEqual(rep.min_vow_preservation, 0.90)
        self.assertGreaterEqual(rep.ratchet_ia_vs_best_baseline, 1.80)
        self.assertEqual(rep.academy_hazards_vetoed, 2)
        self.assertEqual(rep.external_monologue_leaks, 0)

    def test_demo_snapshot_serializable(self) -> None:
        snap = CulturalRatchetAcademyEngine.run_demo_snapshot()
        self.assertEqual(snap["final_library_nodes"], 31)
        self.assertTrue(snap["strict_monotonic_ratchet"])


if __name__ == "__main__":
    unittest.main()
