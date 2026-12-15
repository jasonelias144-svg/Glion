"""Unit tests for Brick 37: Purpose-Aligned Intuition (TelosIntuitionCoupler)."""

from __future__ import annotations

import unittest

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    IntuitionEngine,
    MemoryEngram,
    SubconsciousMemoryLake,
    TelosGoalSpec,
    TelosIntuitionCoupler,
)


class TestTelosAlignedIntuition(unittest.TestCase):
    def test_nudges_align_with_primary_goal_and_pivot_on_goal_shift(self) -> None:
        lake = SubconsciousMemoryLake()
        lake.store_engram(MemoryEngram("e_math", "verify math theorem", ("math", "theorem", "proof"), salience=0.85))
        lake.store_engram(MemoryEngram("e_code", "optimize code loop", ("code", "loop", "optimize"), salience=0.85))
        lake.store_engram(MemoryEngram("e_noise", "bake sourdough bread", ("bread", "flour", "oven"), salience=0.98))

        canvas = FractalCanvas(height=6, width=16)
        mono = InteriorMonologue()
        engine = IntuitionEngine(lake=lake, canvas=canvas, monologue=mono, intuition_threshold=0.50)
        coupler = TelosIntuitionCoupler(intuition=engine, alignment_threshold=0.30)

        coupler.sync_primary_purpose(TelosGoalSpec("g1", "math", 1, "theorem proof", 0.95))
        n1 = coupler.pulse_aligned_intuition(ticks=6)
        self.assertGreaterEqual(len(n1), 1)
        self.assertEqual(n1[0].source_engrams, ("e_math",))

        coupler.sync_primary_purpose(TelosGoalSpec("g2", "code", 1, "loop optimize", 0.95))
        n2 = coupler.pulse_aligned_intuition(ticks=6)
        self.assertGreaterEqual(len(n2), 1)
        self.assertEqual(n2[0].source_engrams, ("e_code",))
        self.assertEqual(mono.count_by_role("query"), 0)


if __name__ == "__main__":
    unittest.main()
