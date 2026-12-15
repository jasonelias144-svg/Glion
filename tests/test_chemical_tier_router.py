"""Unit tests for ChemicalTierRouter escalation, fatigue throttling, immune failover, and reflex bypass."""

from __future__ import annotations

import unittest

from fractal_chem import (
    CallableModelAdapter,
    ChemicalTierRouter,
    EpistemicStatus,
    ModelCapability,
)
from sim_env import DevelopmentalOrganism, OrganismConfig


class TestChemicalTierRouter(unittest.TestCase):
    def setUp(self) -> None:
        self.org = DevelopmentalOrganism(domains=["math"], config=OrganismConfig())
        self.router = ChemicalTierRouter()
        self.org.register_specialist(
            "slm",
            CallableModelAdapter(lambda q: ("a", 0.85), ModelCapability("slm-4b", "lightweight", 0.08)),
        )
        self.org.register_specialist(
            "mid",
            CallableModelAdapter(lambda q: ("b", 0.90), ModelCapability("mid-14b", "midweight", 0.25)),
        )
        self.org.register_specialist(
            "frontier",
            CallableModelAdapter(lambda q: ("c", 0.95), ModelCapability("xl", "frontier", 0.60)),
        )
        self.candidates = ["slm", "mid", "frontier"]

    def test_calm_routes_to_lightweight_and_surprise_escalates_to_frontier(self) -> None:
        d1 = self.router.select("math", "q1", self.candidates, self.org.field, self.org.socket_pool, self.org.immune_guard)
        self.assertEqual(d1.selected_specialist_id, "slm")

        self.org.field.set_level("math", "NE", 1.25)
        self.org.field.set_level("math", "ACh", 1.15)
        d2 = self.router.select("math", "q2", self.candidates, self.org.field, self.org.socket_pool, self.org.immune_guard)
        self.assertEqual(d2.selected_specialist_id, "frontier")

    def test_high_ado_throttles_back_to_lightweight(self) -> None:
        self.org.field.set_level("math", "NE", 0.30)
        self.org.field.set_level("math", "ACh", 0.30)
        self.org.field.set_level("math", "ADO", 1.10)
        d = self.router.select("math", "q3", self.candidates, self.org.field, self.org.socket_pool, self.org.immune_guard)
        self.assertEqual(d.selected_specialist_id, "slm")

    def test_immune_failover_and_fail_closed_quarantine(self) -> None:
        self.org.field.set_level("math", "NE", 1.25)
        self.org.field.set_level("math", "ACh", 1.15)
        self.org.socket_pool.counterexamples.record_failure("frontier", "math", "q_hard", 0.95, 0.05)

        d_fail = self.router.select("math", "q_hard", self.candidates, self.org.field, self.org.socket_pool, self.org.immune_guard)
        self.assertEqual(d_fail.selected_specialist_id, "mid")
        self.assertEqual(d_fail.status, EpistemicStatus.OK)

        # Quarantine remaining candidates -> fail-closed
        self.org.immune_guard._trust["mid"] = 0.10
        self.org.immune_guard._trust["slm"] = 0.10
        d_closed = self.router.select("math", "q_hard", self.candidates, self.org.field, self.org.socket_pool, self.org.immune_guard)
        self.assertIsNone(d_closed.selected_specialist_id)
        self.assertEqual(d_closed.status, EpistemicStatus.QUARANTINED)

    def test_plan_cache_reflex_bypass(self) -> None:
        cache = {"cached_q": "instant_plan"}
        d = self.router.select("math", "cached_q", self.candidates, self.org.field, self.org.socket_pool, self.org.immune_guard, cache)
        self.assertTrue(d.cache_reflex_hit)
        self.assertEqual(d.selected_tier, "reflex_cache")
        self.assertEqual(d.status, EpistemicStatus.OK)


if __name__ == "__main__":
    unittest.main()
