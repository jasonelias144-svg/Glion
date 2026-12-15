"""Unit tests for Brick 72 DreamIncubationEngine (REM recombination & waking Epistemic Firewall)."""

from __future__ import annotations

import unittest

from model_avatar import DreamIncubationEngine


class TestDreamIncubationEngine(unittest.TestCase):
    def test_rem_incubation_and_fever_dream_rejection(self) -> None:
        rep = DreamIncubationEngine().run_default_benchmark()
        self.assertEqual(rep.gems_in_lake, 5)
        self.assertEqual(rep.dream_pairs_recombined, 10)
        self.assertGreaterEqual(rep.breakthroughs_promoted, 1)
        self.assertGreaterEqual(rep.dream_hallucinations_tossed, 4)
        self.assertGreater(rep.incubation_gain_ratio, 1.0)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)
        for row in rep.candidate_rows:
            if "fever_dream_paradox" in row["source_domains"]:
                self.assertEqual(row["disposition"], "discarded_dream_noise")


if __name__ == "__main__":
    unittest.main()
