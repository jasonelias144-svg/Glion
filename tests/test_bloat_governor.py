"""Unit tests for Glion BloatGovernor."""

from __future__ import annotations

import unittest

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import BloatGovernor, DevelopmentalOrganism, GrowthTelemetryTracker, OrganismConfig


class TestBloatGovernor(unittest.TestCase):
    def test_prunes_bloat_and_preserves_immune_memory(self) -> None:
        org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
        org.register_specialist("core", CallableModelAdapter(lambda _p: ("ACTION: 1", 0.9), ModelCapability("c", "lightweight", 0.08)))
        org.plan_cache["keep"] = "ok"
        org.socket_pool.counterexamples.record_failure("rogue", "planning", "HAZARD_TRAP: x", 0.99, 0.0, "trap")

        s1 = GrowthTelemetryTracker.capture(org, "1.1.0", "ok", 1.0, 0.18, 0.01, 0.0, 1)
        org.register_specialist("dead", CallableModelAdapter(lambda _p: ("ACTION: 0", 0.5), ModelCapability("d", "midweight", 0.35)))
        org.plan_cache["noise"] = "x"
        s2 = GrowthTelemetryTracker.capture(org, "1.1.0", "bloat", 1.0, 0.35, 0.02, 0.0, 2)

        rep = BloatGovernor.enforce(
            org,
            s1,
            s2,
            specialist_hits={"core": 5, "dead": 0},
            reflex_hits={"keep": 3, "noise": 0},
            protected_slots=("core",),
        )
        self.assertTrue(rep.triggered)
        self.assertEqual(rep.pruned_specialists, ["dead"])
        self.assertEqual(rep.pruned_reflex_keys, ["noise"])
        self.assertEqual(rep.counterexamples_after, 1)
        self.assertIn("keep", org.plan_cache)


if __name__ == "__main__":
    unittest.main()
