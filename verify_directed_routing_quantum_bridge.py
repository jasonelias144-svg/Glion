"""Verification Suite 158: Brick 141 — Multi-Agent Record (MA-01-multiagent_CGPT.txt: Role-Placement Graphs, Finite-Capacity Directed Routing, Exact Fixed-Gain Reserves, Quantum Measurement Cleanup & Open Worlds Adaptive Routing)."""

from __future__ import annotations

from model_avatar import DirectedRoutingQuantumBridgeEngine


def main() -> None:
    engine = DirectedRoutingQuantumBridgeEngine()
    try:
        rep = engine.run_bridge_session(session_id="verify_directed_routing_quantum_bridge_brick141")
    finally:
        engine.close()

    assert rep.theorems_detected_in_text == 6
    assert rep.lam_alternating < 0.0 < rep.lam_grouped
    assert abs(rep.mu_crit_exact - 0.207757864503) < 1e-9
    assert rep.delay_n0_lam < 0.0 < rep.delay_n1_lam
    assert abs(rep.w_crit - (175.0 / 12.0)) < 1e-5
    assert abs(rep.gradient_cross_time - 1.85270) < 1e-4
    assert abs(rep.state_20_0_deadline - 0.811344) < 1e-5
    assert abs(rep.d_star - (1.0 / 35.0)) < 1e-6
    assert abs(rep.k_dagger_exact - 2.2463796243) < 1e-6
    assert abs(rep.gain_sharpening_ratio - 6.14322) < 1e-3
    assert rep.quantum_max_op_error < 1e-15
    assert rep.anf_3bit_clifford == 128
    assert rep.anf_3bit_nonclifford == 128
    assert abs(rep.dqi_toffoli_budget - (19.0 / 81.0)) < 1e-6
    assert rep.adaptive_jobs_12_steps == 4096
    assert rep.theorems_passed == 5
    assert rep.theorems_total == 5
    assert rep.utility_u_bridge >= 0.99
    assert rep.bridge_ia_vs_best_baseline >= 2.00
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.lateral_bridges_wired == 3
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_bridge_verified is True
    assert rep.bridge_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 141 Directed Routing & Quantum Bridge (Suite 158): "
        f"real={rep.used_real_file} (file={rep.anchor_filename}, words={rep.anchor_words_ingested}, "
        f"MB={rep.anchor_bytes / (1024 * 1024):.2f}, sha={rep.anchor_sha256_prefix}, thms_txt={rep.theorems_detected_in_text}), "
        f"theorems={rep.theorems_passed}/{rep.theorems_total} "
        f"(lam_alt={rep.lam_alternating:.6f}, lam_grp={rep.lam_grouped:+.6f}, mu_crit={rep.mu_crit_exact:.6f}, "
        f"W_crit={rep.w_crit:.4f}, t_cross={rep.gradient_cross_time:.4f}, K_dag={rep.k_dagger_exact:.4f} [{rep.gain_sharpening_ratio:.2f}x], "
        f"ANF={rep.anf_3bit_clifford}/{rep.anf_3bit_nonclifford}, DQI={rep.dqi_toffoli_budget * 100:.2f}%, jobs12={rep.adaptive_jobs_12_steps}), "
        f"U_bridge={rep.utility_u_bridge:.4f} vs (grad={rep.blind_gradient_baseline_u:.4f}, "
        f"adapt={rep.unchecked_adaptive_baseline_u:.4f}, IA_bridge={rep.bridge_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, bridges={rep.lateral_bridges_wired}/3, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_bridge_verified}, "
        f"vetoed={rep.bridge_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
