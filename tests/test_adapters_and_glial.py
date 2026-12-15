"""Unit tests for modular_ai adapters, MotifClassifier, and UnifiedGlialMemorySystem edge cases."""

from __future__ import annotations

import unittest

from chem_lang import ChemicalField, CoreLexicon, MotifClassifier
from chem_lang.adapters import ChemicalPlanCacheAdapter, ChemicalTopologyAdapter
from unified_glial import GapJunctionNetwork, StoredFact, UnifiedGlialMemorySystem


class _DummyCache:
    def __init__(self) -> None:
        self.items: dict[str, str] = {"q": "plan_0"}

    def get(self, q: str) -> str | None:
        return self.items.get(q)

    def put(self, q: str, plan: str) -> None:
        self.items[q] = plan


class _DummyTopology:
    def dispatch(self, req: str, mode: str) -> object:
        return type("Resp", (), {"mode": mode, "succeeded": True, "draft_abandoned": False, "steps_used": 1})()


class TestAdaptersAndGlial(unittest.TestCase):
    def test_plan_cache_write_blocked_without_da_burst(self) -> None:
        field = ChemicalField(["code"], CoreLexicon.DEFAULT_TAUS)
        cache = ChemicalPlanCacheAdapter(_DummyCache(), field, "code")
        field.set_level("code", "DA", 0.20)
        self.assertFalse(cache.put("new_q", "plan_1"))
        field.set_level("code", "DA", 1.10)
        self.assertTrue(cache.put("new_q", "plan_1"))

    def test_topology_escalation_and_desensitization_tapering(self) -> None:
        field = ChemicalField(["code"], CoreLexicon.DEFAULT_TAUS)
        field.set_level("code", "NE", 1.30)
        field.set_level("code", "5HT", 1.20)

        # Fresh onset: static escalates two steps to planner; planner clamps cleanly at planner
        topo_fresh = ChemicalTopologyAdapter(_DummyTopology(), field, "code")
        self.assertEqual(topo_fresh.select_mode("static"), "planner")
        topo_clamp = ChemicalTopologyAdapter(_DummyTopology(), field, "code")
        self.assertEqual(topo_clamp.select_mode("planner"), "planner")

        # Repeated sustained flood desensitizes HT1A/alpha1, tapering escalation to prevent thrashing
        self.assertEqual(topo_fresh.select_mode("static"), "cascade")

    def test_gap_junction_validation_and_max_hops(self) -> None:
        net = GapJunctionNetwork(max_hops=1)
        with self.assertRaises(ValueError):
            net.connect("a", "a", 0.5)
        with self.assertRaises(ValueError):
            net.connect("a", "b", 1.5)
        net.connect("a", "b", 0.5)
        net.connect("b", "c", 0.5)
        reached = net.diffuse_bfs("a", 1.0)
        self.assertIn("b", reached)
        self.assertNotIn("c", reached)

    def test_glial_cooldown_recovery_and_prune_cap(self) -> None:
        mem = UnifiedGlialMemorySystem(max_prune_fraction=0.40)
        mem.add_fact(StoredFact("f1", "code", "factual", "alpha", confidence=0.9, utility=0.1))
        self.assertEqual(mem.prune_domain("code"), [])

        for i in range(2, 6):
            mem.add_fact(StoredFact(f"f{i}", "code", "factual", f"fact_{i}", confidence=0.7, utility=0.1))
        removed = mem.prune_domain("code")
        self.assertEqual(len(removed), 2)
        self.assertEqual(len(mem.facts), 3)

        mem.observe_recall("code", "factual", helpful=4, retracted=1)
        self.assertFalse(mem.should_consult("code", "factual"))
        for _ in range(3):
            mem.tick_cooldowns()
        self.assertTrue(mem.should_consult("code", "factual"))

    def test_motif_classifier_returns_neutral_on_flat_field(self) -> None:
        field = ChemicalField(["code"], CoreLexicon.DEFAULT_TAUS)
        reading = MotifClassifier().classify(field, "code")
        self.assertEqual(reading.dominant, "NEUTRAL_BASELINE")


if __name__ == "__main__":
    unittest.main()
