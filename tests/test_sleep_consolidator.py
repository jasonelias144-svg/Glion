"""Unit tests for SleepConsolidator: A2A gating, NREM priority/washout, and REM hallucination filtering."""

from __future__ import annotations

import unittest

from chem_lang import ChemicalField, CoreLexicon
from unified_glial import (
    EpisodicTrace,
    GapJunctionNetwork,
    SleepConsolidator,
    StoredFact,
    UnifiedGlialMemorySystem,
)


class TestSleepConsolidator(unittest.TestCase):
    def test_a2a_sleep_trigger_gate(self) -> None:
        field = ChemicalField(["code"], CoreLexicon.DEFAULT_TAUS)
        sc = SleepConsolidator()
        field.set_level("code", "ADO", 0.25)
        self.assertFalse(sc.should_sleep(field, "code"))
        field.set_level("code", "ADO", 1.05)
        self.assertTrue(sc.should_sleep(field, "code"))

    def test_nrem_priority_ranks_multi_step_wins_and_skips_low_gain(self) -> None:
        sc = SleepConsolidator(replay_priority_min=0.80)
        high = EpisodicTrace("hard_q", "code", "multi_plan", da_gain=0.90, steps_used=4)
        low = EpisodicTrace("easy_q", "code", "trivial", da_gain=0.20, steps_used=1)
        self.assertGreater(sc.replay_priority(high), 0.80)
        self.assertLess(sc.replay_priority(low), 0.80)

    def test_rem_blocks_unverified_hallucinations(self) -> None:
        junctions = GapJunctionNetwork(max_hops=1)
        junctions.connect("code", "math", conductance=0.60)
        glial = UnifiedGlialMemorySystem(junctions=junctions)
        glial.add_fact(StoredFact("f1", "code", "factual", "alpha", confidence=0.9, utility=0.9))
        glial.add_fact(StoredFact("f2", "math", "factual", "beta", confidence=0.9, utility=0.9))
        field = ChemicalField(["code", "math"], CoreLexicon.DEFAULT_TAUS)

        sc = SleepConsolidator(rem_verify_threshold=0.75)
        tested, promoted = sc.run_rem(field, "code", glial, shadow_verifier=lambda a, b: 0.30)
        self.assertEqual(tested, 1)
        self.assertEqual(promoted, [])
        self.assertNotIn("rem_f1_f2", glial.facts)

    def test_rem_handles_isolated_domain_cleanly(self) -> None:
        glial = UnifiedGlialMemorySystem(junctions=GapJunctionNetwork())
        glial.add_fact(StoredFact("f1", "solo", "factual", "alpha", confidence=0.9, utility=0.9))
        field = ChemicalField(["solo"], CoreLexicon.DEFAULT_TAUS)
        tested, promoted = SleepConsolidator().run_rem(field, "solo", glial, shadow_verifier=lambda a, b: 0.99)
        self.assertEqual(tested, 0)
        self.assertEqual(promoted, [])

    def test_full_sleep_cycle_washes_ado_and_restores_wake_state(self) -> None:
        field = ChemicalField(["code"], CoreLexicon.DEFAULT_TAUS)
        field.set_level("code", "ADO", 1.20)
        glial = UnifiedGlialMemorySystem()
        rec = CoreLexicon.default_receptors()["D1"]
        rec.surface_fraction = 0.30

        report = SleepConsolidator().run_sleep_cycle(
            field=field,
            domain="code",
            glial_memory=glial,
            traces=[],
            shadow_verifier=lambda a, b: 0.0,
            receptors_to_restore=[rec],
        )
        self.assertAlmostEqual(report.ado_after, 1.20 * 0.30, places=6)
        self.assertEqual(rec.surface_fraction, 1.0)
        self.assertAlmostEqual(field.get("code", "NE"), 0.25)
        self.assertAlmostEqual(field.get("code", "ACh"), 0.25)


if __name__ == "__main__":
    unittest.main()
