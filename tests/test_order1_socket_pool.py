"""Unit tests for CounterexampleMemory, Order1SocketPool, and live socketed DevelopmentalOrganism."""

from __future__ import annotations

import json
import unittest

from chem_lang import CounterexampleMemory
from fractal_chem import (
    CallableModelAdapter,
    EpistemicStatus,
    ModelCapability,
    Order1SocketPool,
)
from sim_env import DevelopmentalOrganism, OrganismConfig, WorldEvent


class TestOrder1SocketPool(unittest.TestCase):
    def test_counterexample_memory_normalization_and_roundtrip(self) -> None:
        mem = CounterexampleMemory()
        mem.record_failure("sp_a", "math", "  Solve   Matrix  ", 0.95, 0.05)
        self.assertTrue(mem.is_blocked("sp_a", "math", "solve matrix"))
        self.assertFalse(mem.is_blocked("sp_b", "math", "solve matrix"))

        payload = json.loads(json.dumps(mem.snapshot()))
        mem2 = CounterexampleMemory()
        mem2.restore(payload)
        self.assertTrue(mem2.is_blocked("sp_a", "math", "solve matrix"))
        self.assertEqual(len(mem2), 1)

    def test_socket_pool_maps_refuse_abstain_and_ok(self) -> None:
        pool = Order1SocketPool(abstain_threshold=0.30)
        pool.register("sp_ref", CallableModelAdapter(lambda q: ("REFUSE: disallowed", 0.0)))
        pool.register("sp_abs", CallableModelAdapter(lambda q: ("unsure", 0.15)))
        pool.register("sp_ok", CallableModelAdapter(lambda q: ("42", 0.90)))

        self.assertEqual(pool.invoke("sp_ref", "math", "x").outcome.status, EpistemicStatus.REFUSE)
        self.assertEqual(pool.invoke("sp_abs", "math", "x").outcome.status, EpistemicStatus.ABSTAIN)
        self.assertEqual(pool.invoke("sp_ok", "math", "x").outcome.status, EpistemicStatus.OK)

    def test_counterexample_survives_sleep_and_clears_on_hotswap(self) -> None:
        org = DevelopmentalOrganism(domains=["math", "code"], config=OrganismConfig())
        rogue = CallableModelAdapter(
            fn=lambda q: ("bad", 0.95),
            capability=ModelCapability(model_id="rogue-v1", tier="lightweight", metabolic_cost=0.10),
        )
        good = CallableModelAdapter(
            fn=lambda q: ("good", 0.90),
            capability=ModelCapability(model_id="good-v2", tier="midweight", metabolic_cost=0.20),
        )
        org.register_specialist("sp_rogue", rogue)

        org.step(WorldEvent(0, "t", "math", "bad_query", "sp_rogue", 0.0, 0.05, 1, 0.05))
        self.assertTrue(org.socket_pool.counterexamples.is_blocked("sp_rogue", "math", "bad_query"))

        # Trigger sleep in math -> counterexample must remain intact
        org.field.set_level("math", "ADO", 1.20)
        org.step(WorldEvent(1, "t", "math", "other_query", "sp_math", 0.85, 0.90, 3, 0.25))
        self.assertTrue(org.socket_pool.counterexamples.is_blocked("sp_rogue", "math", "bad_query"))

        # Repeat bad_query is blocked before compute
        tel = org.step(WorldEvent(2, "t", "math", "bad_query", "sp_rogue", 0.0, 0.05, 1, 0.05))
        self.assertTrue(tel.blocked_by_counterexample)
        self.assertEqual(tel.status, EpistemicStatus.QUARANTINED)

        # Hot-swap clears counterexample and rehabilitates slot
        hist = org.swap_specialist("sp_rogue", good)
        self.assertEqual(hist, ["rogue-v1", "good-v2"])
        tel_ok = org.step(WorldEvent(3, "t", "math", "bad_query", "sp_rogue", 0.0, 0.92, 1, 0.05))
        self.assertEqual(tel_ok.status, EpistemicStatus.OK)
        self.assertFalse(tel_ok.blocked_by_counterexample)


if __name__ == "__main__":
    unittest.main()
