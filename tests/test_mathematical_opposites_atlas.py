"""Unit tests for Brick 134: MathematicalOppositesAtlasEngine."""

from __future__ import annotations

import unittest

from model_avatar import (
    AMTO_CLAIM_STATUS_LABELS,
    AMTO_RESULT_REGISTER,
    MathematicalOppositesAtlasEngine,
)


class TestMathematicalOppositesAtlasEngine(unittest.TestCase):
    def test_amto_register_and_labels_constants(self) -> None:
        self.assertEqual(len(AMTO_CLAIM_STATUS_LABELS), 10)
        self.assertEqual(len(AMTO_RESULT_REGISTER), 22)

    def test_portable_fallback_opposites_atlas(self) -> None:
        engine = MathematicalOppositesAtlasEngine()
        try:
            rep = engine.run_opposites_atlas_session(
                use_real_files_if_present=False,
                session_id="test_brick134_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_master_file)
        self.assertEqual(rep.stage_011_files_cataloged, 1)
        self.assertEqual(rep.claim_status_labels_indexed, 10)
        self.assertEqual(rep.registered_results_indexed, 22)
        self.assertEqual(rep.theorem_checks_passed, 5)
        self.assertEqual(rep.hexagram_group_order, 24)
        self.assertEqual(rep.hexagram_fixed_incidences, 192)
        self.assertEqual(rep.hexagram_burnside_orbits, 8)
        self.assertEqual(len(rep.grounded_generations), 3)
        self.assertGreaterEqual(rep.utility_u_amto, 0.99)
        self.assertEqual(rep.lateral_bridges_wired, 3)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_amto_verified)
        self.assertEqual(rep.epistemic_rigor_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
