"""Unit tests for TheoryPracticeMasteryLoop (Cobb-Douglas oscillation, rewrites & form variety)."""

from __future__ import annotations

import unittest

from model_avatar import TheoryPracticeMasteryLoop


class TestTheoryPracticeMastery(unittest.TestCase):
    def test_alternating_dominates_unbalanced_modes(self) -> None:
        rep = TheoryPracticeMasteryLoop.run_mastery_comparison(cycles=10)
        self.assertTrue(rep.dominates_unbalanced)
        self.assertGreaterEqual(rep.alternations, 6)
        self.assertGreaterEqual(len(rep.unique_forms_practiced), 4)
        self.assertTrue(rep.complexity_escalated)
        self.assertGreater(rep.mean_draft_to_rewrite_gain, 0.15)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
