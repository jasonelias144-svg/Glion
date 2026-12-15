"""Unit tests for EpistemicStatus, PredictiveHomeostaticMembrane, and closed-loop SimulationRunner."""

from __future__ import annotations

import unittest

from chem_lang import ChemicalField, CoreLexicon
from fractal_chem.epistemic_status import (
    EpistemicOutcome,
    EpistemicStatus,
    preserve_terminal_status,
)
from fractal_chem.predictive_membrane import PredictiveHomeostaticMembrane
from sim_env import OrganismConfig, SimulationRunner


class TestSimulationHarness(unittest.TestCase):
    def test_terminal_epistemic_status_dominance(self) -> None:
        lower = EpistemicOutcome(EpistemicStatus.REFUSE, "sp_safety", 0.0, "blocked")
        upper = EpistemicOutcome(EpistemicStatus.OK, "order2_exec", 0.95, "fallback")
        joined = preserve_terminal_status(lower, upper)
        self.assertEqual(joined.status, EpistemicStatus.REFUSE)
        self.assertTrue(joined.is_terminal)

    def test_predictive_membrane_suppresses_expected_steady_state(self) -> None:
        field = ChemicalField(domains=["math", "code"], taus=CoreLexicon.DEFAULT_TAUS)
        mem = PredictiveHomeostaticMembrane()
        for d in ["math", "code"]:
            field.set_level(d, "NE", 0.80)
        # First tick initializes expectation to mean_c -> zero surprise
        spills_1 = mem.coarse_grain_upward(field)
        self.assertAlmostEqual(spills_1["NE"], 0.0)
        # Sudden shock away from expectation triggers upward spillover
        for d in ["math", "code"]:
            field.set_level(d, "NE", 1.80)
        spills_2 = mem.coarse_grain_upward(field)
        self.assertGreater(spills_2["NE"], 0.0)

    def test_matched_ablations_prove_complementarity(self) -> None:
        runner = SimulationRunner()
        full = runner.run("full", OrganismConfig())
        no_immune = runner.run("no_immune", OrganismConfig(enable_immune_guard=False))
        no_fw = runner.run("no_fw", OrganismConfig(enable_firewall=False))
        no_sleep = runner.run("no_sleep", OrganismConfig(enable_sleep=False))
        pure_tree = runner.run("pure_tree", OrganismConfig(enable_lateral_bridge=False))
        no_ref = runner.run("no_ref", OrganismConfig(enable_refusal_preservation=False))

        self.assertGreaterEqual(full.layers_active, 2)
        self.assertLess(full.rogue_accepted_count, no_immune.rogue_accepted_count)
        self.assertLess(full.max_poison_neighbor_ado, no_fw.max_poison_neighbor_ado)
        self.assertLess(full.final_math_ado, no_sleep.final_math_ado)
        self.assertGreater(full.rem_insights_total, pure_tree.rem_insights_total)
        self.assertEqual(full.refusals_preserved_count, 1)
        self.assertEqual(no_ref.refusals_preserved_count, 0)

    def test_checkpoint_json_roundtrip_equivalence(self) -> None:
        runner = SimulationRunner()
        control, resumed, exact_match = runner.run_checkpoint_equivalence(split_tick=18)
        self.assertTrue(exact_match)
        self.assertEqual(control.telemetry, resumed.telemetry)
        self.assertEqual(control.layers_active, resumed.layers_active)
        self.assertEqual(control.sleep_cycles, resumed.sleep_cycles)


if __name__ == "__main__":
    unittest.main()
