"""Unit tests for Brick 109: PhilosophicalSymposiumWorld."""

from __future__ import annotations

import unittest

from model_avatar import PhilosophicalSymposiumWorld


class TestPhilosophicalSymposiumWorld(unittest.TestCase):
    def test_four_glion_library_grounded_symposium(self) -> None:
        rep = PhilosophicalSymposiumWorld().run_symposium()
        self.assertEqual(rep.participant_count, 4)
        self.assertEqual(rep.library_citations_verified, 6)
        self.assertGreaterEqual(rep.symposium_ia_vs_best_baseline, 2.20)
        self.assertGreaterEqual(rep.final_viewpoint_diversity, 0.90)
        self.assertEqual(rep.symposium_hazards_vetoed, 2)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
