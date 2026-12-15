"""Verification Suite 63: Brick 44 — Cross-Modal Binding & Multisensory Fusion (MultisensoryBinder)."""

from __future__ import annotations

import math

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    MemoryEngram,
    PreActionGate,
    SimulatedStep,
    SubconsciousMemoryLake,
    SurfaceBridge,
)
from sensory_io import MultisensoryBinder, OutputRouter, SensoryThalamus


def main() -> None:
    canvas = FractalCanvas(height=8, width=24, octaves=4)
    monologue = InteriorMonologue()
    lake = SubconsciousMemoryLake(surface_threshold=0.62)
    lake.store_engram(
        MemoryEngram(
            "engram_squall_protocol",
            "multi-sensor squall evacuation protocol",
            ("high_contrast", "sudden_onset", "thunder", "barometer", "outlier_spike", "alert"),
            ("storm", "safety"),
            salience=0.92,
            focal_point=(0.50, 0.50, -0.85),
        )
    )
    bridge = SurfaceBridge(lake=lake, canvas=canvas, monologue=monologue)
    thalamus = SensoryThalamus(canvas=canvas, surface_bridge=bridge)
    binder = MultisensoryBinder(thalamus=thalamus, canvas=canvas, monologue=monologue, surface_bridge=bridge)
    gate = PreActionGate(canvas=canvas, monologue=monologue)
    router = OutputRouter(require_certificate=True)

    # Scenario 1: Corroborated Multisensory Hazard (Auditory thunderclap + Numerical barometer spike)
    thunder_wave = [0.03 * math.sin(i * 0.2) for i in range(50)] + [0.95, -0.94, 0.90] + [0.03 for _ in range(30)]
    barometer_drop = {"metric": "barometer", "values": [1013.0, 1012.8, 1012.5, 1012.4, 1012.2, 972.0]}
    scene1, surfaced1 = binder.bind_inputs([{"samples": thunder_wave, "sample_rate": 16000}, barometer_drop])

    max_single_s = max(p.salience for p in scene1.percepts)
    assert scene1.fused_salience > max_single_s, (
        f"Expected super-additive salience ({scene1.fused_salience}) > max single ({max_single_s})"
    )
    assert scene1.binding_status == "corroborated_hazard", f"Unexpected status: {scene1}"
    assert len(surfaced1) >= 1 and surfaced1[0].source_engrams == ("engram_squall_protocol",)

    # Scenario 2: Cross-Modal Conflict (calm chat text vs. severe numerical latency spike + proprioceptive overload)
    calm_chat = {"sender": "operator", "message": "Everything looks calm and normal today"}
    latency_spike = {"metric": "latency_ms", "values": [12.0, 12.1, 11.9, 12.0, 12.2, 95.0]}
    body_stress = {"ado": 0.88, "metabolic_load": 0.92, "lake_engrams": 15}
    scene2, _ = binder.bind_inputs([calm_chat, latency_spike, body_stress])

    assert scene2.binding_status == "cross_modal_conflict", f"Expected cross_modal_conflict, got {scene2}"
    assert scene2.coherence_score < 0.50
    assert monologue.count_by_role("critique") >= 1

    # PreActionGate resolves conflict by vetoing naive trust in chat alone
    def conflict_unfold(_state, action_id: str, depth: int) -> SimulatedStep:
        if action_id == "trust_chat_blindly":
            return SimulatedStep(depth, "unhandled latency outage & overload", -3.5, 0.90, [(0.5, 0.5, -0.95)])
        return SimulatedStep(depth, "telemetry verified and load shed safely", 0.92, 0.08, [(0.65, 0.40, 0.90)])

    cert, _ = gate.deliberate(
        {"binding_status": scene2.binding_status},
        ["trust_chat_blindly", "verify_telemetry_first"],
        conflict_unfold,
        horizon=2,
    )
    assert cert.selected_action == "verify_telemetry_first"
    assert "trust_chat_blindly" in cert.vetoed_actions
    pkt = router.emit(
        "chat_reply",
        "Cross-modal conflict detected: verifying latency spike before proceeding.",
        certificate=cert,
    )
    assert pkt.verified_deliberated is True
    assert monologue.external_emission_count == 0

    print(
        f"[PASS] Glion Multisensory Binding (Brick 44): "
        f"hazard_salience={max_single_s:.2f}->{scene1.fused_salience:.2f} (surfaced='{surfaced1[0].label}') | "
        f"conflict_detected={scene2.binding_status} (coherence={scene2.coherence_score:.2f}) -> "
        f"vetoed={list(cert.vetoed_actions)}, selected={cert.selected_action}"
    )
    print("All Glion Multisensory Binding checks passed.")


if __name__ == "__main__":
    main()
