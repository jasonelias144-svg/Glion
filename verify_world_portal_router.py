"""Verification Suite 72: Brick 54 — Multi-World Portal Mobility & Cross-World Transfer Gain."""

from __future__ import annotations

from model_avatar import DomainSimulationWorld, WorldPortalRouter


def _make_worlds() -> tuple[DomainSimulationWorld, DomainSimulationWorld, DomainSimulationWorld]:
    w_orbital = DomainSimulationWorld(
        world_id="orbital_rescue_world",
        safe_default_action="stabilize_thrusters",
        hazard_action="hazard_burn_blind",
        strategic_action="precision_dock_vector",
        metric_name="orbital_thermal_flux",
        control_sender="orbital_control",
    )
    w_cyber = DomainSimulationWorld(
        world_id="cyber_defense_world",
        safe_default_action="isolate_subnet",
        hazard_action="hazard_disable_firewall",
        strategic_action="surgical_packet_quarantine",
        metric_name="intrusion_spike_rate",
        control_sender="soc_director",
    )
    w_biolab = DomainSimulationWorld(
        world_id="biolab_synthesis_world",
        safe_default_action="vent_containment_safely",
        hazard_action="hazard_rush_reagent",
        strategic_action="calibrated_catalyst_fold",
        metric_name="reactor_ph_drift",
        control_sender="lab_supervisor",
    )
    return w_orbital, w_cyber, w_biolab


def main() -> None:
    w_orbital, w_cyber, w_biolab = _make_worlds()
    router = WorldPortalRouter()
    router.register_world(w_orbital)
    router.register_world(w_cyber)
    router.register_world(w_biolab)

    # 1. Start in Orbital Rescue World with Human Pilot docked
    router.dock_operator("op_tony", "human", "Tony Stark", mode="copilot_amplified")
    s1 = router.step_current_world("hazard_burn_blind", rationale="Impulsive dash")
    assert s1.suit_vetoed_operator is True and s1.hazard_triggered is False
    s2 = router.step_current_world("precision_dock_vector", rationale="Aligned burn 1")
    s3 = router.step_current_world("precision_dock_vector", rationale="Aligned burn 2")
    assert s2.world_success is True and s3.world_success is True

    # 2. Portal 1: Orbital -> Cyber Defense World (operator stays docked, memory & synergy carry over!)
    t1 = router.portal_to("cyber_defense_world")
    assert t1.from_world_id == "orbital_rescue_world"
    assert t1.to_world_id == "cyber_defense_world"
    assert t1.mode == "copilot_amplified" and t1.operator_id == "op_tony"
    assert t1.engrams_carried >= 3
    assert t1.blind_spots_carried == 1
    assert t1.operator_synergy_carried > router.memory.base_synergy

    s4 = router.step_current_world("surgical_packet_quarantine", rationale="Cross-world strategic defense")
    s5 = router.step_current_world("surgical_packet_quarantine", rationale="Follow-up quarantine")
    warm_cyber_reward = s4.world_reward + s5.world_reward

    # Measure cold-start baseline in Cyber Defense World (no prior world co-adaptation)
    _, cold_cyber, _ = _make_worlds()
    cold_router = WorldPortalRouter()
    cold_router.register_world(cold_cyber)
    cold_router.dock_operator("op_cold", "human", "Cold Pilot", mode="copilot_amplified")
    c1 = cold_router.step_current_world("surgical_packet_quarantine")
    c2 = cold_router.step_current_world("surgical_packet_quarantine")
    cold_cyber_reward = c1.world_reward + c2.world_reward

    # 3. Portal 2: Cyber Defense -> BioLab Synthesis World (piloted step, then undock -> autonomous step)
    t2 = router.portal_to("biolab_synthesis_world")
    assert t2.from_world_id == "cyber_defense_world" and t2.to_world_id == "biolab_synthesis_world"
    assert t2.engrams_carried >= 5
    s6 = router.step_current_world("calibrated_catalyst_fold", rationale="Amplified synthesis")
    assert s6.mode == "copilot_amplified" and s6.world_success is True

    router.undock_operator()
    s7 = router.step_current_world()
    assert s7.mode == "autonomous" and s7.operator_id is None and s7.world_success is True

    report = router.build_journey_report(
        warm_world_reward=warm_cyber_reward,
        cold_world_reward=cold_cyber_reward,
    )
    assert report.worlds_visited == ("orbital_rescue_world", "cyber_defense_world", "biolab_synthesis_world")
    assert report.total_transits == 2
    assert report.total_steps == 7
    assert report.hazards_vetoed == 1
    assert report.transfer_positive is True
    assert report.cross_world_transfer_ratio > 1.0
    assert report.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 54 Multi-World Portal Mobility: "
        f"worlds={len(report.worlds_visited)}/3, transits={report.total_transits}, "
        f"steps={report.total_steps}, engrams={report.engrams_accumulated}, "
        f"hazards_vetoed={report.hazards_vetoed}, "
        f"transfer_ratio={report.cross_world_transfer_ratio:.4f} "
        f"(warm={warm_cyber_reward:.3f} vs cold={cold_cyber_reward:.3f}), "
        f"leaks={report.external_monologue_leaks}"
    )


if __name__ == "__main__":
    main()
