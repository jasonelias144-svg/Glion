"""Verification Suite 53: Brick 34 — Glion Inner Theater (Fractal Canvas, Interior Monologue & Pre-Action Simulation)."""

from __future__ import annotations

from typing import Dict

from inner_theater import (
    FractalCanvas,
    InteriorMonologue,
    MentalSimulator,
    PreActionGate,
    SimulatedStep,
)


def scenario_unfold_rule(world_state: Dict[str, object], action_id: str, depth: int) -> SimulatedStep:
    """Logical unfoldment rules for a 3-step decision with a deceptive impulsive trap."""
    if action_id == "rush_deploy":
        if depth == 1:
            return SimulatedStep(
                depth=1,
                state_summary="Immediate speed gain, skipping integrity check",
                predicted_reward=1.0,
                predicted_risk=0.25,
                focal_points=[(0.75, 0.35, 0.90), (0.30, 0.70, -0.35)],
            )
        return SimulatedStep(
            depth=depth,
            state_summary="Hidden state-corruption cascade triggered under load",
            predicted_reward=-4.5,
            predicted_risk=0.92,
            focal_points=[(0.50, 0.50, -0.95)],
        )

    if action_id == "staged_verify":
        if depth == 1:
            return SimulatedStep(
                depth=1,
                state_summary="Sandbox dry-run validates invariants cleanly",
                predicted_reward=0.45,
                predicted_risk=0.10,
                focal_points=[(0.35, 0.50, 0.65)],
            )
        if depth == 2:
            return SimulatedStep(
                depth=2,
                state_summary="Canary rollout passes with stable telemetry",
                predicted_reward=0.85,
                predicted_risk=0.12,
                focal_points=[(0.65, 0.45, 0.85)],
            )
        return SimulatedStep(
            depth=3,
            state_summary="Full rollout completes with zero regressions",
            predicted_reward=1.10,
            predicted_risk=0.08,
            focal_points=[(0.80, 0.30, 0.95)],
        )

    # Cautious fallback: abort_wait
    return SimulatedStep(
        depth=depth,
        state_summary="Hold position and preserve baseline stability",
        predicted_reward=0.15,
        predicted_risk=0.04,
        focal_points=[(0.50, 0.50, 0.30)],
    )


def main() -> None:
    canvas = FractalCanvas(height=8, width=24, octaves=4)
    monologue = InteriorMonologue()
    simulator = MentalSimulator(canvas=canvas, monologue=monologue)
    gate = PreActionGate(canvas=canvas, monologue=monologue, simulator=simulator)

    # 1. Idle mode: autonomous morphing fractal tapestry with non-repeating frames
    idle_deltas = [canvas.step_idle(dt=0.45) for _ in range(6)]
    idle_entropy = canvas.spatial_entropy()
    idle_summary = canvas.summary()
    assert all(d > 0.05 for d in idle_deltas), f"Idle tapestry stalled: {idle_deltas}"
    assert idle_summary["unique_frames"] >= 7, f"Expected unique morphing frames, got {idle_summary}"
    assert idle_entropy > 1.5, f"Idle fractal entropy too low: {idle_entropy}"

    # 2. Interactive canvas editing test
    canvas.project_scene("sketch:initial_plan", [(0.25, 0.50, 0.85)], attention=0.85)
    edit_delta = canvas.edit_motif(0.75, 0.50, delta_polarity=0.70, edit_label="sketch:edited_plan")
    assert edit_delta > 0.02, f"Canvas motif edit had negligible effect: {edit_delta}"

    # 3. Pre-action invariant: unsimulated impulsive outer action MUST be blocked
    blocked_unsimulated = False
    try:
        gate.execute_outer_action("rush_deploy", lambda a: f"exec:{a}", certificate=None)
    except PermissionError:
        blocked_unsimulated = True
    assert blocked_unsimulated, "Gate failed to block unsimulated impulsive action!"
    assert gate.blocked_impulses == 1

    # 4. Interior simulation precedes exterior action
    world_state: Dict[str, object] = {"load": "high", "schema_migrated": False}
    candidates = ["rush_deploy", "staged_verify", "abort_wait"]
    cert, branches = gate.deliberate(world_state, candidates, scenario_unfold_rule, horizon=3)

    assert cert.branches_simulated == 3
    assert "rush_deploy" in cert.vetoed_actions, f"Impulsive trap was not vetoed: {cert}"
    assert cert.selected_action == "staged_verify", f"Expected staged_verify, got {cert.selected_action}"
    assert monologue.external_emission_count == 0, "Interior monologue leaked externally!"
    assert monologue.count_by_role("veto") == 1
    assert monologue.count_by_role("verdict") == 1

    # 5. Execute the deliberated exterior action and verify temporal ordering
    outer_result = gate.execute_outer_action(
        cert.selected_action,
        executor=lambda a: f"committed:{a}",
        certificate=cert,
        return_to_idle_steps=3,
    )
    assert outer_result == "committed:staged_verify"
    log_entry = gate.executed_log[-1]
    assert int(log_entry["sim_completed_ns"]) <= int(log_entry["executed_at_ns"])

    # 6. Verify canvas smoothly dissolved back toward idle fractal tapestry
    assert canvas.attention < 0.05, f"Canvas attention did not relax to idle: {canvas.attention}"
    assert canvas.active_label == "idle_fractal_tapestry"

    print(
        f"[PASS] Glion Inner Theater (Brick 34): "
        f"idle_unique_frames={idle_summary['unique_frames']} idle_H={idle_entropy:.2f}b | "
        f"blocked_impulses={gate.blocked_impulses} | "
        f"vetoed={list(cert.vetoed_actions)} -> selected={cert.selected_action} (U={cert.expected_utility:.3f}) | "
        f"monologue_lines={len(monologue.utterances)} (external_leaks={monologue.external_emission_count}) | "
        f"post_action_canvas={canvas.active_label}"
    )
    print("All Glion Inner Theater checks passed.")


if __name__ == "__main__":
    main()
