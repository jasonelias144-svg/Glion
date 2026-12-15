"""Unit tests for Brick 70 CreativeEnsembleEngine (Nash-Bargained Taste Consensus)."""

from __future__ import annotations

import unittest

from model_avatar import CreativeEnsembleEngine


class TestCreativeEnsembleEngine(unittest.TestCase):
    def test_nash_consensus_and_minority_protection(self) -> None:
        rep = CreativeEnsembleEngine().run_ensemble_benchmark()
        self.assertEqual(rep.members_admitted, 3)
        self.assertTrue(rep.forged_member_blocked)
        self.assertGreater(rep.ensemble_nsw, rep.best_dictator_nsw)
        self.assertGreater(rep.ensemble_ia_ratio, 1.0)
        self.assertTrue(rep.rawlsian_floor_improved)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
