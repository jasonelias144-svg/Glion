"""Unit tests for Brick 143: FocusedCurriculumGuardrailEngine."""

from __future__ import annotations

import unittest

from model_avatar import (
    CANONICAL_CURRICULUM_AUDITS,
    FOCUSED_GLION_PHASES,
    LATERAL_CURRICULUM_BRIDGES,
    FocusedCurriculumGuardrailEngine,
)


class TestFocusedCurriculumGuardrailEngine(unittest.TestCase):
    def test_constants(self) -> None:
        self.assertEqual(len(CANONICAL_CURRICULUM_AUDITS), 5)
        self.assertEqual(len(LATERAL_CURRICULUM_BRIDGES), 3)
        self.assertEqual(len(FOCUSED_GLION_PHASES), 4)

    def test_portable_fallback_curriculum(self) -> None:
        engine = FocusedCurriculumGuardrailEngine()
        try:
            rep = engine.run_curriculum_session(
                use_real_file_if_present=False,
                session_id="test_brick143_fallback",
            )
        finally:
            engine.close()

        self.assertFalse(rep.used_real_file)
        self.assertEqual(rep.rounds_detected_in_text, 6)
        self.assertEqual(rep.overparam_proposals_blocked, 2)
        self.assertGreaterEqual(rep.approved_micro_adapter_ratio, 20.0)
        self.assertAlmostEqual(rep.record1_loss_drop_nats, -1.3290, places=4)
        self.assertTrue(rep.replay_triggered_on_regression)
        self.assertAlmostEqual(rep.arm_b_val_gain_nats, -0.0249, places=4)
        self.assertAlmostEqual(rep.recorded_entropy_lift, 0.0649, places=4)
        self.assertEqual(rep.delta_max_abs_diff, 0.0)
        self.assertLess(rep.delta_compression_ratio, 0.35)
        self.assertLessEqual(rep.projected_release_mb, 150.0)
        self.assertEqual(rep.glion_phases_compiled, 4)
        self.assertEqual(rep.boundary_accuracy, 1.0)
        self.assertEqual(rep.audits_passed, 5)
        self.assertEqual(rep.audits_total, 5)
        self.assertGreaterEqual(rep.utility_u_curr, 0.99)
        self.assertGreaterEqual(rep.curr_ia_vs_best_baseline, 2.00)
        self.assertEqual(rep.lateral_bridges_wired, 3)
        self.assertTrue(rep.sqlite_cold_reopen_verified)
        self.assertTrue(rep.taxonomy_zoom_to_curr_verified)
        self.assertEqual(rep.curr_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
