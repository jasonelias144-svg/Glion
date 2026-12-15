"""Unit tests for Brick 36: Spontaneous Intuition Engine."""

from __future__ import annotations

import unittest

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    IntuitionEngine,
    MemoryEngram,
    SubconsciousMemoryLake,
)


class TestSpontaneousIntuition(unittest.TestCase):
    def test_unprompted_non_compelling_suggestion_and_prior_learning(self) -> None:
        lake = SubconsciousMemoryLake()
        lake.store_engram(
            MemoryEngram("e_diag", "inspect memory cache", ("cache", "leak", "memory"), salience=0.9)
        )
        canvas = FractalCanvas(height=6, width=16)
        mono = InteriorMonologue()
        engine = IntuitionEngine(lake=lake, canvas=canvas, monologue=mono, intuition_threshold=0.55)
        engine.register_background_tension("loop1", "memory cache leak rising", weight=0.95)

        suggs = engine.pulse_idle(ticks=5)
        self.assertGreaterEqual(len(suggs), 1)
        s = suggs[0]
        self.assertFalse(s.compelling)
        self.assertTrue(s.rationale_opaque)
        self.assertEqual(mono.count_by_role("query"), 0)

        before = engine.significance_prior("e_diag")
        engine.respond_to_suggestion(s, "ignore")
        self.assertEqual(engine.significance_prior("e_diag"), before)

        engine.respond_to_suggestion(s, "follow", outcome_value=1.0)
        self.assertGreater(engine.significance_prior("e_diag"), before)


if __name__ == "__main__":
    unittest.main()
