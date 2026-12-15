"""Verification Suite 157: Brick 140 — Multi-Agent Record (MA-00-multiagent_DPSK-GMNI.txt: Coordination-Mode Churn, Stigmergic Memory Traps, Delayed Hysteresis & Bach Canon Spatial Polyphony)."""

from __future__ import annotations

from model_avatar import CoordinationChurnPolyphonyEngine


def main() -> None:
    engine = CoordinationChurnPolyphonyEngine()
    try:
        rep = engine.run_polyphony_session(session_id="verify_coordination_polyphony_brick140")
    finally:
        engine.close()

    assert rep.theorems_detected_in_text == 5
    assert abs(rep.tau_crit_years - 21.7732) < 0.01
    assert abs(rep.theta_crit - 8.8226) < 0.01
    assert abs(rep.i_ponr - 0.9092) < 0.01
    assert rep.polity_b_hysteresis_collapsed is True
    assert rep.polity_d_freeze_recovered is True
    assert abs(rep.tainter_mu_max - 0.208) < 0.005
    assert abs(rep.w1_i_pinch - 0.8934) < 0.005
    assert rep.modularity_sabotage_gain_x > 200.0
    assert abs(rep.spatial_eps_c_star - (2.0 / 15.0)) < 1e-5
    assert abs(rep.spatial_i_poly_modular - 0.5192) < 0.002
    assert rep.theorems_passed == 5
    assert rep.theorems_total == 5
    assert rep.utility_u_polyphony >= 0.99
    assert rep.polyphony_ia_vs_best_baseline >= 2.00
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.lateral_bridges_wired == 3
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_polyphony_verified is True
    assert rep.polyphony_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 140 Coordination Churn & Spatial Polyphony (Suite 157): "
        f"real={rep.used_real_file} (file={rep.anchor_filename}, words={rep.anchor_words_ingested}, "
        f"MB={rep.anchor_bytes / (1024 * 1024):.2f}, sha={rep.anchor_sha256_prefix}, thms_txt={rep.theorems_detected_in_text}), "
        f"theorems={rep.theorems_passed}/{rep.theorems_total} "
        f"(tau_crit={rep.tau_crit_years:.2f}y, theta_crit={rep.theta_crit:.2f}, I_ponr={rep.i_ponr:.4f}, "
        f"mu_max={rep.tainter_mu_max:.3f}, I_pinch={rep.w1_i_pinch:.4f}, mod_gain={rep.modularity_sabotage_gain_x:.1f}x, "
        f"eps_c*={rep.spatial_eps_c_star:.4f}, I_poly_mod={rep.spatial_i_poly_modular:.4f}), "
        f"U_poly={rep.utility_u_polyphony:.4f} vs (reactive={rep.hyper_reactive_monolith_baseline_u:.4f}, "
        f"severed={rep.severed_interface_baseline_u:.4f}, IA_poly={rep.polyphony_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, bridges={rep.lateral_bridges_wired}/3, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_polyphony_verified}, "
        f"vetoed={rep.polyphony_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
