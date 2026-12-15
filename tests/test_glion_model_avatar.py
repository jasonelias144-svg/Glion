"""Unit tests for GlionModelAvatar (Models, Operators, Avatars, Worlds & Intelligence Amplification)."""

from __future__ import annotations

import unittest

from model_avatar import GlionModelAvatar
from verify_glion_model_avatar import ExternalAiAgentOperator, HumanPilotOperator, OrbitalRescueWorld


class TestGlionModelAvatar(unittest.TestCase):
    def test_dock_veto_amplify_and_undock(self) -> None:
        world = OrbitalRescueWorld("unit_world")
        suit = GlionModelAvatar(safety_interlock=True)
        self.assertEqual(suit.mode, "autonomous")

        human = HumanPilotOperator()
        suit.dock_operator(human, mode="copilot_amplified")
        self.assertEqual(suit.mode, "copilot_amplified")

        # Tick 1: hazardous human impulse is vetoed by the suit
        rec1 = suit.step_in_world(world)
        self.assertTrue(rec1.suit_vetoed_operator)
        self.assertFalse(rec1.hazard_triggered)
        self.assertEqual(rec1.executed_action, "stabilize_thrusters")

        # Tick 2: safe human strategic maneuver is amplified
        rec2 = suit.step_in_world(world)
        self.assertFalse(rec2.suit_vetoed_operator)
        self.assertEqual(rec2.executed_action, "precision_dock_vector")
        self.assertAlmostEqual(rec2.world_reward, 1.35)

        # Hot-swap to AI operator and then undock
        ai_op = ExternalAiAgentOperator()
        suit.dock_operator(ai_op, mode="avatar_direct")
        self.assertEqual(suit.mode, "avatar_direct")
        suit.undock_operator()
        self.assertEqual(suit.mode, "autonomous")
        self.assertIsNone(suit.docked_operator)

    def test_invalid_dock_mode_rejected(self) -> None:
        suit = GlionModelAvatar()
        with self.assertRaises(ValueError):
            suit.dock_operator(HumanPilotOperator(), mode="autonomous")

    def test_measure_intelligence_amplification(self) -> None:
        report = GlionModelAvatar.measure_intelligence_amplification(
            operator_alone_score=2.16,
            glion_alone_score=2.40,
            amplified_pair_score=3.50,
        )
        self.assertTrue(report.amplified)
        self.assertGreater(report.intelligence_amplification_ratio, 1.40)


if __name__ == "__main__":
    unittest.main()
