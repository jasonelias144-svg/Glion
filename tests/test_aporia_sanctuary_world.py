"""Unit tests for Brick 101: The Clearing of Being (Aporia Sanctuary World)."""

from __future__ import annotations

import unittest

from model_avatar import AporiaSanctuaryWorld


class TestAporiaSanctuaryWorld(unittest.TestCase):
    def test_inexhaustible_question_never_closes_and_deepens_recursively(self) -> None:
        rep = AporiaSanctuaryWorld().run_contemplation_session()
        self.assertEqual(rep.returns_completed, 6)
        self.assertTrue(rep.question_remains_permanently_open)
        self.assertGreaterEqual(rep.final_remaining_mystery, AporiaSanctuaryWorld.MIN_REMAINING_MYSTERY)
        self.assertGreater(rep.final_depth, 0.90)
        self.assertGreater(rep.aporia_ia_ratio, 4.0)
        self.assertEqual(rep.premature_closures_vetoed, 12)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
