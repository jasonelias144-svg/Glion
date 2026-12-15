"""Unit tests for v2.7.0 /ensemble Creative Ensemble demo snapshot."""

from __future__ import annotations

import unittest

from model_avatar import CreativeEnsembleEngine


class TestV270EnsembleControlPlane(unittest.TestCase):
    def test_ensemble_snapshot_clean(self) -> None:
        snap = CreativeEnsembleEngine.run_demo_snapshot()
        self.assertEqual(snap["members_admitted"], 3)
        self.assertTrue(snap["forged_member_blocked"])
        self.assertGreater(snap["ensemble_nsw"], snap["best_dictator_nsw"])
        self.assertGreater(snap["ensemble_ia_ratio"], 1.0)
        self.assertTrue(snap["rawlsian_floor_improved"])
        self.assertEqual(snap["sandbox_truth_leaks"], 0)
        self.assertEqual(snap["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
