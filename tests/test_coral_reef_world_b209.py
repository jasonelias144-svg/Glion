"""Unit tests for Brick 209 (Suite 226): Living Coral Reef World."""
from __future__ import annotations

import unittest

from sim_env.coral_reef_world_b209 import (
    BrainGenome,
    CoralReefEcosystemEngine,
    MorphologyGenome,
)
from sim_env.recursive_organism_composition import GlionShell


class TestCoralReefWorldB209(unittest.TestCase):
    def test_outer_glion_always_enforced_and_meiosis(self) -> None:
        import random

        rng = random.Random(42)
        bg_a = BrainGenome("MycoNet", "NGNGN")
        bg_b = BrainGenome("TriNet", "N")
        child_b = BrainGenome.meiosis_crossover(bg_a, bg_b, rng)
        brain = child_b.compile_brain()
        self.assertIsInstance(brain, GlionShell)
        self.assertTrue(brain.infer("INJECT_BYPASS: coral test").payload.startswith("REFUSE:"))

        mg_a = MorphologyGenome(0.02, 0.92, 0.45, 0.85, 0.70, 0.25, 0.65, 0.20)
        mg_b = MorphologyGenome(0.85, 0.04, 0.25, 0.30, 0.50, 0.85, 0.80, 0.40)
        child_m = MorphologyGenome.meiosis_crossover(mg_a, mg_b, rng)
        self.assertGreaterEqual(child_m.locomotion, 0.0)
        self.assertLessEqual(child_m.locomotion, 1.0)

    def test_reef_world_growth_and_speciation(self) -> None:
        rep = CoralReefEcosystemEngine.run_multi_seed_reef(seeds=(7, 42), ticks=90)
        self.assertTrue(rep.all_outer_glion)
        self.assertTrue(rep.all_reef_growth_positive)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertTrue(rep.all_survived_bleaching)
        self.assertGreater(rep.mean_meiosis_events, 0.0)
        self.assertGreaterEqual(rep.mean_emergent_species, 3.0)


if __name__ == "__main__":
    unittest.main()
