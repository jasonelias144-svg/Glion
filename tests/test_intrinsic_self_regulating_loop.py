"""Unit tests for Glion IntrinsicDriveEngine and SelfRegulatingDevelopmentalLoop."""

from __future__ import annotations

import unittest

from sim_env import IntrinsicDriveEngine, SelfRegulatingDevelopmentalLoop


class TestIntrinsicSelfRegulatingLoop(unittest.TestCase):
    def test_zero_prompt_autonomous_drive_valuation_mutation_and_pruning(self) -> None:
        rep = SelfRegulatingDevelopmentalLoop.run_autonomous(cycles=8)
        actions = [s.goal.action_type for s in rep.steps]
        self.assertIn("EXPLORE_FRONTIER", actions)
        self.assertIn("IMAGINE_SYNTHESIS", actions)
        self.assertIn("MYELINATE_AND_PRUNE", actions)
        self.assertGreaterEqual(rep.valuation_mutations, 2)
        self.assertGreater(rep.final_g_index, rep.initial_g_index)

    def test_internal_valuation_shifts_on_boredom_and_bloat(self) -> None:
        drive = IntrinsicDriveEngine(["math", "code"])
        drive.record_outcome("math", 0.95)
        drive.record_outcome("code", 0.95)
        v_bored = drive.adapt_valuation(mean_ado=0.10, growth_regime="STEADY_PLATEAU")
        self.assertGreater(v_bored.w_imagination, 0.50)

        v_bloat = drive.adapt_valuation(mean_ado=0.20, growth_regime="BLOAT_WARNING")
        self.assertGreater(v_bloat.w_efficiency, 0.50)


if __name__ == "__main__":
    unittest.main()
