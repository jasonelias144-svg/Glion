"""Verification Suite 17: Order-3 multi-agent federation with ChemicalTierRouter, firewalled failover, and immune broadcasts."""

from __future__ import annotations

import json

from fractal_chem import CallableModelAdapter, EpistemicStatus, ModelCapability
from sim_env import DevelopmentalOrganism, FederatedCoordinator, OrganismConfig


def _build_agent(agent_tag: str) -> DevelopmentalOrganism:
    org = DevelopmentalOrganism(domains=["math", "code"], config=OrganismConfig())
    org.register_specialist(
        "slm_slot",
        CallableModelAdapter(lambda q: (f"{agent_tag}:slm({q})", 0.86), ModelCapability(f"{agent_tag}-slm-4b", "lightweight", 0.08)),
    )
    org.register_specialist(
        "frontier_slot",
        CallableModelAdapter(lambda q: (f"{agent_tag}:frontier({q})", 0.94), ModelCapability(f"{agent_tag}-xl", "frontier", 0.60)),
    )
    org.register_specialist(
        "shared_rogue",
        CallableModelAdapter(lambda q: (f"hallucinated({q})", 0.96), ModelCapability("shared-rogue-v1", "lightweight", 0.05)),
    )
    return org


def main() -> None:
    fed = FederatedCoordinator()
    a_res = _build_agent("research")
    a_eng = _build_agent("engineering")
    a_ops = _build_agent("ops")

    cands = {"math": ["slm_slot", "frontier_slot"], "code": ["slm_slot", "frontier_slot"]}
    fed.register_agent("agent_research", a_res, cands)
    fed.register_agent("agent_engineering", a_eng, cands)
    fed.register_agent("agent_ops", a_ops, cands)
    fed.connect_agents("agent_research", "agent_engineering", conductance=0.70)
    fed.connect_agents("agent_engineering", "agent_ops", conductance=0.70)
    fed.connect_agents("agent_research", "agent_ops", conductance=0.70)

    # 1. Calm local routing on agent_research -> lightweight SLM
    r1 = fed.dispatch("agent_research", tick=0, domain="math", query="routine_eigen")
    assert r1.executing_agent_id == "agent_research" and not r1.delegated and r1.selected_tier == "lightweight"
    print(f"[PASS] Calm Local Dispatch: exec={r1.executing_agent_id}, tier={r1.selected_tier}, delegated={r1.delegated}")

    # 2. Local surprise escalation on agent_research -> frontier socket
    a_res.field.set_level("math", "NE", 1.25)
    a_res.field.set_level("math", "ACh", 1.15)
    r2 = fed.dispatch("agent_research", tick=1, domain="math", query="hard_theorem")
    assert r2.executing_agent_id == "agent_research" and r2.selected_tier == "frontier"
    print(f"[PASS] Local Surprise Escalation: exec={r2.executing_agent_id}, tier={r2.selected_tier}")

    # 3. Cross-agent failover: block all local candidates on agent_research -> delegates to agent_engineering
    a_res.socket_pool.counterexamples.record_failure("slm_slot", "math", "blocked_q", 0.95, 0.05)
    a_res.socket_pool.counterexamples.record_failure("frontier_slot", "math", "blocked_q", 0.95, 0.05)
    r3 = fed.dispatch("agent_research", tick=2, domain="math", query="blocked_q")
    assert r3.delegated and r3.executing_agent_id in ("agent_engineering", "agent_ops") and r3.status == EpistemicStatus.OK
    print(f"[PASS] Cross-Agent Immune Failover: primary=agent_research -> delegated to {r3.executing_agent_id}")

    # 4. Order-3 Poison Isolation Firewall: poison agent_ops with ADO=1.60 -> firewalled & skipped on failover
    a_ops.field.set_level("math", "ADO", 1.60)
    a_ops.field.set_level("code", "ADO", 1.60)
    r4 = fed.dispatch("agent_research", tick=3, domain="math", query="blocked_q")
    assert "agent_ops" in r4.firewalled_agents and r4.executing_agent_id == "agent_engineering"
    print(f"[PASS] Order-3 Poison Firewall: isolated={r4.firewalled_agents}, safe_failover={r4.executing_agent_id}")

    # 5. Immune broadcast across open bridge (agent_research -> agent_engineering, skipping isolated agent_ops)
    fed.agent_candidates["agent_research"]["code"] = ["shared_rogue"]
    r5 = fed.dispatch("agent_research", tick=4, domain="code", query="poison_prompt", external_verification=0.05)
    assert "agent_engineering" in r5.immune_broadcast_targets
    assert "agent_ops" not in r5.immune_broadcast_targets
    assert a_eng.socket_pool.counterexamples.is_blocked("shared_rogue", "code", "poison_prompt")
    print(f"[PASS] Federated Immune Broadcast: inoculated={r5.immune_broadcast_targets} (isolated skipped)")

    # 6. Full federation JSON snapshot/restore round-trip
    snap = json.loads(json.dumps(fed.snapshot(), sort_keys=True))
    fed2 = FederatedCoordinator()
    fed2.register_agent("agent_research", _build_agent("research"), cands)
    fed2.register_agent("agent_engineering", _build_agent("engineering"), cands)
    fed2.register_agent("agent_ops", _build_agent("ops"), cands)
    fed2.restore(snap)
    assert fed2.agents["agent_engineering"].socket_pool.counterexamples.is_blocked("shared_rogue", "code", "poison_prompt")
    print("[PASS] Federation JSON Snapshot/Restore: exact multi-agent state preserved")
    print("All Order-3 multi-agent federation checks passed.")


if __name__ == "__main__":
    main()
