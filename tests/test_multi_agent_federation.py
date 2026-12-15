"""Unit tests for Order-3 FederatedCoordinator multi-agent routing, firewalling, and immune broadcasts."""

from __future__ import annotations

import json
import unittest

from fractal_chem import CallableModelAdapter, EpistemicStatus, ModelCapability
from sim_env import DevelopmentalOrganism, FederatedCoordinator, OrganismConfig


def _make_org(tag: str) -> DevelopmentalOrganism:
    org = DevelopmentalOrganism(domains=["math", "code"], config=OrganismConfig())
    org.register_specialist(
        "slm",
        CallableModelAdapter(lambda q: (f"{tag}:slm", 0.85), ModelCapability(f"{tag}-slm", "lightweight", 0.08)),
    )
    org.register_specialist(
        "xl",
        CallableModelAdapter(lambda q: (f"{tag}:xl", 0.94), ModelCapability(f"{tag}-xl", "frontier", 0.60)),
    )
    org.register_specialist(
        "rogue",
        CallableModelAdapter(lambda q: ("bad", 0.96), ModelCapability("rogue-1", "lightweight", 0.05)),
    )
    return org


class TestMultiAgentFederation(unittest.TestCase):
    def test_cross_agent_failover_and_poison_firewall(self) -> None:
        fed = FederatedCoordinator()
        a1, a2, a3 = _make_org("a1"), _make_org("a2"), _make_org("a3")
        cands = {"math": ["slm", "xl"], "code": ["slm", "xl"]}
        fed.register_agent("a1", a1, cands)
        fed.register_agent("a2", a2, cands)
        fed.register_agent("a3", a3, cands)
        fed.connect_agents("a1", "a2", 0.70)
        fed.connect_agents("a1", "a3", 0.70)

        # Isolate a3 with poison ADO shock and block a1's local slots
        a3.field.set_level("math", "ADO", 1.60)
        a3.field.set_level("code", "ADO", 1.60)
        a1.socket_pool.counterexamples.record_failure("slm", "math", "q_fail", 0.95, 0.05)
        a1.socket_pool.counterexamples.record_failure("xl", "math", "q_fail", 0.95, 0.05)

        res = fed.dispatch("a1", tick=0, domain="math", query="q_fail")
        self.assertTrue(res.delegated)
        self.assertEqual(res.executing_agent_id, "a2")
        self.assertIn("a3", res.firewalled_agents)
        self.assertEqual(res.status, EpistemicStatus.OK)

    def test_federation_fails_closed_when_all_reachable_agents_blocked(self) -> None:
        fed = FederatedCoordinator()
        a1, a2 = _make_org("a1"), _make_org("a2")
        cands = {"math": ["slm"]}
        fed.register_agent("a1", a1, cands)
        fed.register_agent("a2", a2, cands)
        fed.connect_agents("a1", "a2", 0.70)

        a1.socket_pool.counterexamples.record_failure("slm", "math", "q_bad", 0.95, 0.05)
        a2.socket_pool.counterexamples.record_failure("slm", "math", "q_bad", 0.95, 0.05)

        res = fed.dispatch("a1", tick=0, domain="math", query="q_bad")
        self.assertIsNone(res.executing_agent_id)
        self.assertEqual(res.status, EpistemicStatus.QUARANTINED)

    def test_immune_broadcast_and_snapshot_restore(self) -> None:
        fed = FederatedCoordinator()
        a1, a2 = _make_org("a1"), _make_org("a2")
        fed.register_agent("a1", a1, {"code": ["rogue"]})
        fed.register_agent("a2", a2, {"code": ["rogue", "slm"]})
        fed.connect_agents("a1", "a2", 0.70)

        res = fed.dispatch("a1", tick=0, domain="code", query="bad_prompt", external_verification=0.05)
        self.assertEqual(res.immune_broadcast_targets, ("a2",))
        self.assertTrue(a2.socket_pool.counterexamples.is_blocked("rogue", "code", "bad_prompt"))

        snap = json.loads(json.dumps(fed.snapshot(), sort_keys=True))
        fed_copy = FederatedCoordinator()
        fed_copy.register_agent("a1", _make_org("a1"), {"code": ["rogue"]})
        fed_copy.register_agent("a2", _make_org("a2"), {"code": ["rogue", "slm"]})
        fed_copy.restore(snap)
        self.assertTrue(fed_copy.agents["a2"].socket_pool.counterexamples.is_blocked("rogue", "code", "bad_prompt"))


if __name__ == "__main__":
    unittest.main()
