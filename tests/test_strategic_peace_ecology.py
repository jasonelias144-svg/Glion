"""Unit tests for Brick 132: StrategicPeaceEcologyEngine."""

from __future__ import annotations

import unittest

from model_avatar import FIVE_ELEMENT_POSTURES, StrategicPeaceEcologyEngine


class TestStrategicPeaceEcologyEngine(unittest.TestCase):
    def test_five_elements_constant(self) -> None:
        self.assertEqual(len(FIVE_ELEMENT_POSTURES), 5)

    def test_portable_fallback_strategic_peace(self) -> None:
        engine = StrategicPeaceEcologyEngine()
        try:
            rep = engine.run_strategic_peace_session(
                use_real_files_if_present=False,
                session_id="test_brick132_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_files)
        self.assertEqual(rep.five_elements_indexed, 5)
        self.assertEqual(rep.distortions_rejected, 3)
        self.assertEqual(rep.authentic_signals_preserved, 3)
        self.assertEqual(rep.composition_301_accuracy, 1.0)
        self.assertGreaterEqual(rep.utility_u_peace, 0.94)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_strategy_verified)
        self.assertEqual(rep.strategy_ethics_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
