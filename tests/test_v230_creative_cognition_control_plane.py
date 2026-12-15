"""Unit tests for v2.3.0 /mastery and /sandbox demo snapshots."""

from __future__ import annotations

import unittest

from model_avatar import ExpansionContractionEngine, TheoryPracticeMasteryLoop


class TestV230CreativeCognitionControlPlane(unittest.TestCase):
    def test_snapshots_clean(self) -> None:
        m = TheoryPracticeMasteryLoop.run_demo_snapshot()
        s = ExpansionContractionEngine.run_demo_snapshot()
        self.assertTrue(m["dominates_unbalanced"])
        self.assertTrue(s["zero_survivor"]["all_discarded_honestly"])
        self.assertEqual(s["sandbox_truth_leaks"], 0)
        self.assertEqual(m["external_monologue_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
