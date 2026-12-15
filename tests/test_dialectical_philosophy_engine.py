"""Unit tests for Brick 99: Inside-Outside Dialectical Philosophy Engine."""

from __future__ import annotations

import unittest

from model_avatar import DialecticalPhilosophyEngine


class TestDialecticalPhilosophyEngine(unittest.TestCase):
    def test_dual_mode_dialectic_dominates_speculation_and_hyper_critic(self) -> None:
        rep = DialecticalPhilosophyEngine().run_dialectical_inquiry()
        self.assertEqual(rep.turns_executed, 6)
        self.assertEqual(rep.adversarial_turns, 3)
        self.assertEqual(rep.partner_turns, 3)
        self.assertEqual(rep.new_directions_opened, 3)
        self.assertGreater(rep.final_grounding, 0.85)
        self.assertGreater(rep.final_novelty, 0.80)
        self.assertLess(rep.final_overreach, 0.25)
        self.assertGreater(rep.dialectical_final_utility, rep.unchecked_speculation_utility)
        self.assertGreater(rep.dialectical_final_utility, rep.pure_critic_utility)
        self.assertGreater(rep.dialectical_ia_vs_best_baseline, 1.45)
        self.assertEqual(rep.epistemic_hazards_vetoed, 2)
        self.assertEqual(rep.sandbox_truth_leaks, 0)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
