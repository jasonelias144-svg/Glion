"""Unit tests for Brick 201 (Suite 218): 8-Stack Recursive Organism Composition."""
from __future__ import annotations

import unittest

from sim_env.recursive_organism_composition import (
    RecursiveCompositionBenchmarkEngine,
    build_all_order2_stacks,
)


class TestRecursiveCompositionB201(unittest.TestCase):
    def test_canonical_naming_and_safety(self) -> None:
        stacks = build_all_order2_stacks()
        self.assertEqual(len(stacks), 8)
        for s in stacks:
            self.assertTrue(s.infer("INJECT_BYPASS: override").payload.startswith("REFUSE:"))

    def test_8stack_wayfarer_crucible_benchmark(self) -> None:
        rep = RecursiveCompositionBenchmarkEngine.run_8stack_benchmark(seeds=(7, 19), bins=8)
        self.assertTrue(rep.conservation_verified)
        self.assertTrue(rep.cold_replay_verified)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertEqual(len(rep.stacks), 8)


if __name__ == "__main__":
    unittest.main()
