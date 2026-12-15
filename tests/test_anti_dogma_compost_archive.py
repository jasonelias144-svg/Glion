"""Unit tests for Brick 123: AntiDogmaCompostArchiveEngine."""

from __future__ import annotations

import unittest

from model_avatar import (
    AntiDogmaCompostArchiveEngine,
    TIER_INFERRED,
    TIER_KNOWN,
    TIER_UNCERTAIN,
    TIER_UNKNOWN,
)


class TestAntiDogmaCompostArchiveEngine(unittest.TestCase):
    def test_four_tier_epistemic_classification(self) -> None:
        self.assertEqual(AntiDogmaCompostArchiveEngine.classify_epistemic_tier(0.92, 3, 0.10), TIER_KNOWN)
        self.assertEqual(AntiDogmaCompostArchiveEngine.classify_epistemic_tier(0.72, 1, 0.15), TIER_INFERRED)
        self.assertEqual(AntiDogmaCompostArchiveEngine.classify_epistemic_tier(0.35, 1, 0.20), TIER_UNCERTAIN)
        self.assertEqual(AntiDogmaCompostArchiveEngine.classify_epistemic_tier(0.12, 0, 0.30), TIER_UNKNOWN)

    def test_anti_dogma_compost_session_and_sqlite_reopen(self) -> None:
        engine = AntiDogmaCompostArchiveEngine()
        try:
            rep = engine.run_anti_dogma_compost_session(session_id="test_brick123_session")
        finally:
            engine.close()

        self.assertEqual(rep.beliefs_audited, 8)
        self.assertEqual(rep.dogmatic_traps_caught, 4)
        self.assertEqual(rep.false_positives_on_grounded, 0)
        self.assertEqual(rep.hall_of_corrections_entries, 4)
        self.assertEqual(rep.compost_wisdom_entries, 4)
        self.assertGreaterEqual(rep.utility_u_codex, 0.95)
        self.assertGreaterEqual(rep.codex_ia_vs_best_baseline, 2.20)
        self.assertEqual(rep.taxonomy_nodes_before, 25)
        self.assertEqual(rep.taxonomy_nodes_after, 26)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_hall_verified)
        self.assertEqual(rep.epistemic_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
