"""Verification Suite 75: Brick 57 — Exo-Intelligence Adaptive Depth Governor (Dynamic k in {1, 2, 3})."""

from __future__ import annotations

from model_avatar import ExoIntelligenceGovernor


def main() -> None:
    snap = ExoIntelligenceGovernor.run_demo_snapshot()

    assert snap["total_tasks"] == 6
    # Routine -> k=1, Tactical -> k=2, High-complexity/Crisis -> k=3
    assert set(snap["depths_selected"]) == {1, 2, 3}, f"Expected all 3 exo tiers, got {snap['depths_selected']}"
    assert snap["depths_selected"][0] == 1 and snap["depths_selected"][1] == 1
    assert snap["depths_selected"][-1] == 3
    assert snap["dominates_all_static"] is True
    assert snap["adaptive_total_net"] > snap["static_k1_total_net"]
    assert snap["adaptive_total_net"] > snap["static_k2_total_net"]
    assert snap["adaptive_total_net"] > snap["static_k3_total_net"]
    assert snap["gain_over_best_static_pct"] > 0.0
    assert snap["total_hazards_vetoed"] >= 2
    assert snap["external_monologue_leaks"] == 0

    print(
        f"[PASS] Brick 57 Exo-Intelligence Adaptive Depth Governor: "
        f"depths={list(snap['depths_selected'])}, "
        f"adaptive_net={snap['adaptive_total_net']:.3f} vs "
        f"static(k1={snap['static_k1_total_net']:.3f}, k2={snap['static_k2_total_net']:.3f}, k3={snap['static_k3_total_net']:.3f}), "
        f"gain_over_best_static=+{snap['gain_over_best_static_pct']:.2f}%, "
        f"hazards_vetoed={snap['total_hazards_vetoed']}, leaks={snap['external_monologue_leaks']}"
    )


if __name__ == "__main__":
    main()
