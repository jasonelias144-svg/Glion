"""Unit tests for Brick 124: OppositionGrammarSynthesisEngine."""

from __future__ import annotations

import unittest

from model_avatar import OPPOSITION_FAMILIES, OppositionGrammarSynthesisEngine


class TestOppositionGrammarSynthesisEngine(unittest.TestCase):
    def test_nine_families_taxonomy_constant(self) -> None:
        self.assertEqual(len(OPPOSITION_FAMILIES), 9)
        self.assertIn("ontological_voids", OPPOSITION_FAMILIES)
        self.assertIn("existential_threats", OPPOSITION_FAMILIES)

    def test_opposition_grammar_session_and_sqlite_reopen(self) -> None:
        engine = OppositionGrammarSynthesisEngine()
        try:
            rep = engine.run_opposition_grammar_session(session_id="test_brick124_session")
        finally:
            engine.close()

        self.assertEqual(rep.tensions_analyzed, 9)
        self.assertEqual(rep.families_covered, 9)
        self.assertEqual(rep.family_classification_accuracy, 1.0)
        self.assertGreaterEqual(rep.mean_relational_emergence_e, 0.94)
        self.assertEqual(rep.boundary_fidelity_score, 1.0)
        self.assertGreaterEqual(rep.utility_u_opp, 0.97)
        self.assertGreaterEqual(rep.opposition_ia_vs_best_baseline, 1.85)
        self.assertEqual(rep.taxonomy_nodes_before, 25)
        self.assertEqual(rep.taxonomy_nodes_after, 26)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_grammar_verified)
        self.assertEqual(rep.opposition_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
