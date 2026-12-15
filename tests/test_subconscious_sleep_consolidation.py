"""Unit tests for Brick 41: SubconsciousSleepConsolidator."""

from __future__ import annotations

import unittest

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    IntuitionEngine,
    MemoryEngram,
    SubconsciousMemoryLake,
    SubconsciousSleepConsolidator,
)


class TestSubconsciousSleepConsolidation(unittest.TestCase):
    def test_prunes_low_utility_and_compresses_cluster_to_archetype(self) -> None:
        lake = SubconsciousMemoryLake()
        canvas = FractalCanvas(height=6, width=16)
        mono = InteriorMonologue()
        intuition = IntuitionEngine(lake=lake, canvas=canvas, monologue=mono)

        for i in range(1, 4):
            eid = f"m_{i}"
            lake.store_engram(
                MemoryEngram(eid, f"math pattern {i}", ("math", "proof", "invariant", f"k{i}"), ("math",), salience=0.82)
            )
            intuition._significance_prior[eid] = 0.75

        lake.store_engram(MemoryEngram("junk_1", "irrelevant", ("junk",), ("junk",), salience=0.20))
        intuition._significance_prior["junk_1"] = 0.15

        rep = SubconsciousSleepConsolidator.consolidate(lake, intuition, prune_threshold=0.48, cluster_min_size=3)
        self.assertEqual(rep.engrams_before, 4)
        self.assertEqual(rep.engrams_after, 1)
        self.assertEqual(rep.pruned_ids, ("junk_1",))
        self.assertEqual(rep.archetypes_created, ("archetype_math",))
        self.assertGreater(intuition.significance_prior("archetype_math"), 0.75)


if __name__ == "__main__":
    unittest.main()
