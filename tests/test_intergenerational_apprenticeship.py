"""Unit tests for Brick 112: IntergenerationalApprenticeshipEngine."""

from __future__ import annotations

import unittest

from model_avatar import IntergenerationalApprenticeshipEngine


class TestIntergenerationalApprenticeship(unittest.TestCase):
    def test_gen2_apprentice_surpasses_mentor_without_cloning(self) -> None:
        rep = IntergenerationalApprenticeshipEngine().run_apprenticeship()
        self.assertTrue(rep.apprentice_surpassed_mentor)
        self.assertEqual(rep.inherited_library_nodes, 28)
        self.assertEqual(rep.gen2_final_library_nodes, 29)
        self.assertGreaterEqual(rep.intergenerational_ia_vs_best_baseline, 1.45)
        self.assertTrue(rep.gen2_zoom_verified_after_reopen)
        self.assertEqual(rep.mentorship_hazards_vetoed, 2)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
