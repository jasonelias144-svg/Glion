"""Unit tests for AlgorithmicStressArena objective programmatic verifiers."""

from __future__ import annotations

import unittest

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import DevelopmentalOrganism, OrganismConfig
from sim_env.algorithmic_stress_arena import AlgorithmicStressArena


class TestAlgorithmicStressArena(unittest.TestCase):
    def test_programmatic_verifiers_accept_optimal_and_reject_flawed(self) -> None:
        arena = AlgorithmicStressArena()

        def good_fn(p: str) -> tuple[str, float]:
            if p.startswith("TOPO_SORT:"):
                return "ACTION: A,B,C,D,E", 0.92
            if p.startswith("KNAPSACK_01:"):
                return "ACTION: i3,i4", 0.92
            if p.startswith("SHORTEST_PATH:"):
                return "ACTION: S->A->C->T", 0.92
            return "ACTION: max(lo, min(hi, x))", 0.92

        org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        org.register_specialist("good", CallableModelAdapter(good_fn, ModelCapability("g", "frontier", 0.5)))
        res = arena.evaluate_specialist(org, "good")
        self.assertTrue(all(r.passed for r in res))

        # Verify code sandbox blocks disallowed tokens
        ok, diag = arena._verify_code_repair("ACTION: __import__('os').system('echo hi')")
        self.assertFalse(ok)
        self.assertEqual(diag, "disallowed_code_token")


if __name__ == "__main__":
    unittest.main()
