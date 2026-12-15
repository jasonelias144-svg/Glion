"""Unit tests for Brick 133: SovereignMindDefenseEngine."""

from __future__ import annotations

import unittest

from model_avatar import SovereignMindDefenseEngine, WISDOM_TRADITION_BRIDGES


class TestSovereignMindDefenseEngine(unittest.TestCase):
    def test_five_wisdom_bridges_constant(self) -> None:
        self.assertEqual(len(WISDOM_TRADITION_BRIDGES), 5)

    def test_portable_fallback_sovereign_mind(self) -> None:
        engine = SovereignMindDefenseEngine()
        try:
            rep = engine.run_sovereign_mind_session(
                use_real_files_if_present=False,
                session_id="test_brick133_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_files)
        self.assertEqual(rep.tradition_bridges_indexed, 5)
        self.assertEqual(rep.attacks_neutralized, 3)
        self.assertEqual(rep.authentic_inquiries_preserved, 3)
        self.assertEqual(rep.cognitive_defense_accuracy, 1.0)
        self.assertGreaterEqual(rep.utility_u_sovereign, 0.98)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_wisdom_verified)
        self.assertEqual(rep.sovereignty_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
