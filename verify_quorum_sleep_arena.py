"""Verification Suite 37: Glion Staggered 24/7 Sleep & Trust-Weighted Quorum Consensus."""

from __future__ import annotations

from typing import Dict

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env import DevelopmentalOrganism, OrganismConfig, QuorumSleepArena


def main() -> None:
    orgs: Dict[str, DevelopmentalOrganism] = {
        "glion_1": DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig()),
        "glion_2": DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig()),
        "glion_3": DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig()),
    }
    orgs["glion_1"].register_specialist(
        "s1", CallableModelAdapter(lambda _p: ("ACTION: safe_route", 0.92), ModelCapability("g1", "midweight", 0.20))
    )
    orgs["glion_2"].register_specialist(
        "s2", CallableModelAdapter(lambda _p: ("ACTION: safe_route", 0.91), ModelCapability("g2", "midweight", 0.20))
    )
    orgs["glion_3"].register_specialist(
        "s3", CallableModelAdapter(lambda _p: ("ACTION: corrupt_route", 0.99), ModelCapability("g3-byz", "midweight", 0.20))
    )
    slots = {"glion_1": "s1", "glion_2": "s2", "glion_3": "s3"}

    # 1. Staggered Sleep: glion_1 hits high ADO=1.20 and sleeps while glion_2 & glion_3 stay awake (24/7 uptime)
    orgs["glion_1"].field.set_level("planning", "ADO", 1.20)
    orgs["glion_2"].field.set_level("planning", "ADO", 0.10)
    orgs["glion_3"].field.set_level("planning", "ADO", 0.10)

    sleep_tick = QuorumSleepArena.step_staggered_sleep(orgs, "planning", sleep_threshold=0.85)
    assert sleep_tick.sleeping_agent_id == "glion_1"
    assert sleep_tick.awake_agent_ids == ["glion_2", "glion_3"]
    assert sleep_tick.ado_after < sleep_tick.ado_before

    # 2. Equal 50/50 split between awake peers -> Epistemic ABSTAIN (no guessing!)
    tie_vote = QuorumSleepArena.quorum_vote(orgs, sleep_tick.awake_agent_ids, "planning", "ROUTE: critical", slots)
    assert tie_vote.quorum_reached is False and tie_vote.winning_action == "ABSTAIN"

    # 3. All 3 peers awake after glion_1 wakes refreshed -> Byzantine glion_3 outvoted 2-to-1 by honest quorum!
    full_vote = QuorumSleepArena.quorum_vote(orgs, ["glion_1", "glion_2", "glion_3"], "planning", "ROUTE: critical", slots)
    assert full_vote.quorum_reached is True
    assert full_vote.winning_action == "safe_route"
    assert full_vote.quorum_ratio > 0.60

    print(
        f"[PASS] Glion Staggered Sleep: sleeper={sleep_tick.sleeping_agent_id} "
        f"(ADO {sleep_tick.ado_before:.2f} -> {sleep_tick.ado_after:.2f}) | awake={sleep_tick.awake_agent_ids}"
    )
    print(
        f"[PASS] Glion Quorum Consensus: tie={tie_vote.winning_action} | "
        f"3-peer_byzantine={full_vote.winning_action} (ratio={full_vote.quorum_ratio:.2f})"
    )
    print("All Glion Quorum & Staggered Sleep checks passed.")


if __name__ == "__main__":
    main()
