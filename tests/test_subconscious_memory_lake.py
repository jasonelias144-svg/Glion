"""Unit tests for Brick 35: Subconscious Memory Lake & Surface Bridge."""

from __future__ import annotations

import unittest

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    MemoryEngram,
    SubconsciousMemoryLake,
    SurfaceBridge,
)


class TestSubconsciousMemoryLake(unittest.TestCase):
    def test_chimeric_recombination_from_vague_query(self) -> None:
        lake = SubconsciousMemoryLake(surface_threshold=0.68)
        lake.store_engram(MemoryEngram("e1", "blue fish", ("blue", "fish"), salience=0.85))
        lake.store_engram(MemoryEngram("e2", "red wings", ("red", "wings"), salience=0.85))
        lake.store_engram(MemoryEngram("e3", "cat tail", ("cat", "tail"), salience=0.85))
        lake.link_engrams("e1", "e2", 0.5)
        lake.link_engrams("e2", "e3", 0.5)

        lake.cast_query("blue fish with red wings and cat tail")
        ideas = lake.incubate(ticks=3)
        chimeras = [i for i in ideas if i.is_chimera]
        self.assertEqual(len(chimeras), 1)
        self.assertEqual(set(chimeras[0].source_engrams), {"e1", "e2", "e3"})

    def test_external_stimulus_surfaces_without_conscious_query(self) -> None:
        lake = SubconsciousMemoryLake(surface_threshold=0.65)
        lake.store_engram(
            MemoryEngram("storm", "harbor shelter", ("thunder", "lightning", "harbor"), salience=0.9)
        )
        canvas = FractalCanvas(height=6, width=16)
        mono = InteriorMonologue()
        bridge = SurfaceBridge(lake=lake, canvas=canvas, monologue=mono)

        ideas = bridge.trigger_by_stimulus("loud thunder and lightning")
        self.assertGreaterEqual(len(ideas), 1)
        self.assertEqual(ideas[0].trigger_source, "external_stimulus")
        self.assertEqual(mono.count_by_role("query"), 0)
        self.assertGreaterEqual(mono.count_by_role("insight"), 1)
        self.assertEqual(mono.external_emission_count, 0)


if __name__ == "__main__":
    unittest.main()
