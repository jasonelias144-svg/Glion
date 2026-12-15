"""Verification Suite 159: Brick 142 — Multi-Agent Record (MA-02-multiagent_GMNI.txt: Theorems A–G — Sequential Clifford-HMR Filtration, Delayed-Relay Floquet Instability, Finite-Deadline Speed Limit, Polymatroid Water-Filling & Transport/Actuation Delay)."""

from __future__ import annotations

from model_avatar import SequentialCleanupPolymatroidDelayEngine


def main() -> None:
    engine = SequentialCleanupPolymatroidDelayEngine()
    try:
        rep = engine.run_ma02_session(session_id="verify_sequential_cleanup_polymatroid_delay_brick142")
    finally:
        engine.close()

    assert rep.theorems_detected_in_text == 7
    assert rep.cswap_max_kraus_err < 1e-15
    assert rep.barrel4_3quad_min_undos == 2
    assert abs(rep.n1_floquet_modulus - 1.039514) < 1e-5
    assert abs(rep.t_inf_z01 - 201.375920) < 1e-4
    assert rep.t_inf_z01 < rep.t_k100_z01 < rep.t_dir_z01
    assert abs(rep.k_dead_220 - 4.6396) < 0.002
    assert abs(rep.pooling_vol_ratio - (1152.0 / 697.0)) < 1e-5
    assert rep.sliver_s_lb_rat_25 > 36.25
    assert abs(rep.shared_s_star_k25 - 49.871770) < 1e-5
    assert abs(rep.m2_ell_max - 17.32868) < 1e-4
    assert abs(rep.m1_lam_l5 - 0.06298) < 1e-4
    assert rep.delay_identity_max_err < 1e-4
    assert rep.audits_passed == 5
    assert rep.audits_total == 5
    assert rep.utility_u_ma02 >= 0.99
    assert rep.ma02_ia_vs_best_baseline >= 2.00
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.lateral_bridges_wired == 3
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_ma02_verified is True
    assert rep.ma02_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 142 Sequential Cleanup, Polymatroids & Delay (Suite 159): "
        f"real={rep.used_real_file} (file={rep.anchor_filename}, words={rep.anchor_words_ingested}, "
        f"MB={rep.anchor_bytes / (1024 * 1024):.2f}, sha={rep.anchor_sha256_prefix}, thms_txt={rep.theorems_detected_in_text}), "
        f"audits={rep.audits_passed}/{rep.audits_total} "
        f"(kraus_err={rep.cswap_max_kraus_err:.1e}, u_min={rep.barrel4_3quad_min_undos}, "
        f"n1_mod={rep.n1_floquet_modulus:.6f}, T_inf={rep.t_inf_z01:.3f}<K100={rep.t_k100_z01:.3f}<dir={rep.t_dir_z01:.3f}, "
        f"K_dead220={rep.k_dead_220:.4f}, pool={rep.pooling_vol_ratio:.4f}x, sliver={rep.sliver_s_lb_rat_25:.4f}>36.25, "
        f"l_max={rep.m2_ell_max:.4f}, id_err={rep.delay_identity_max_err:.2e}), "
        f"U_ma02={rep.utility_u_ma02:.4f} vs (clipped={rep.naive_clipped_baseline_u:.4f}, "
        f"simHMR={rep.simultaneous_hmr_baseline_u:.4f}, IA_ma02={rep.ma02_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, bridges={rep.lateral_bridges_wired}/3, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_ma02_verified}, "
        f"vetoed={rep.ma02_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
