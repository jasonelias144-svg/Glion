"""Verification Suite 74: Brick 56 — Nested Russian-Doll Glions (Glion-1 inside Glion-2 inside Glion-3) & Optimal Depth Law."""

from __future__ import annotations

from model_avatar import NestedGlionStack


def main() -> None:
    # 1. Live 3-deep Russian-Doll Stack: Glion-1 (Strategic Core) -> Glion-2 (Tactical Verifier) -> Glion-3 (Sensorimotor Suit)
    stack3 = NestedGlionStack(depth=3, heterogeneous=True, inject_inner_hazard_tick=1)
    assert len(stack3.suits) == 3
    assert stack3.suits[1].docked_operator is stack3.adapters[0]
    assert stack3.suits[2].docked_operator is stack3.adapters[1]

    # Tick 1: Inner Glion-1 proposes aggressive hazard -> Middle Glion-2 intercepts & refines before Glion-3 acts!
    t1 = stack3.step()
    assert t1.depth == 3
    assert t1.layer_proposals[0] == "hazard_overextend_burn"
    assert t1.layer_proposals[1] == "refined_safe_plan_L2"
    assert t1.vetoes_triggered >= 1
    assert t1.final_executed_action == "refined_safe_plan_L2"
    assert t1.external_monologue_leaks == 0

    # Tick 2: Harmonized 3-layer strategic -> tactical -> sensorimotor execution
    t2 = stack3.step()
    assert t2.layer_proposals == ("strategic_corridor_plan", "tactical_verified_vector")
    assert t2.final_executed_action == "tactical_verified_vector"
    assert t2.net_utility > 1.0
    assert t2.external_monologue_leaks == 0

    # 2. Optimal Depth Sweep (k = 1, 2, 3, 4, 5, 6, 10, 50) comparing Heterogeneous vs. Homogeneous Clones
    audit = NestedGlionStack.run_depth_sweep(depths=(1, 2, 3, 4, 5, 6, 10, 50), live_max_depth=5)
    assert audit.optimal_depth_k_star == 3, f"Expected k*=3, got k*={audit.optimal_depth_k_star}"
    assert audit.glion_3_net_ia > audit.glion_2_net_ia > audit.glion_1_net_ia == 1.0
    assert audit.glion_4_net_ia < audit.glion_3_net_ia
    assert audit.homogeneous_3_net_ia < 1.0  # Pure self-similarity without complementarity loses net efficiency!
    assert audit.glion_50_net_ia < 0.0  # Glion-50 collapses under compounding latency & coordination cost!

    print(
        f"[PASS] Brick 56 Nested Russian-Doll Glions: "
        f"live_3doll_roles={'->'.join(t2.layer_roles)}, "
        f"inner_hazard_intercepted_by_L2=True, "
        f"k*={audit.optimal_depth_k_star} (IA_net: k1={audit.glion_1_net_ia:.3f}, "
        f"k2={audit.glion_2_net_ia:.3f}, k3={audit.glion_3_net_ia:.3f}, k4={audit.glion_4_net_ia:.3f}, "
        f"k50={audit.glion_50_net_ia:.2f}), "
        f"hom_clone_k3={audit.homogeneous_3_net_ia:.3f} (<1.0), leaks=0"
    )


if __name__ == "__main__":
    main()
