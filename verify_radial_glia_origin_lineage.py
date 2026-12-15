"""Verification Suite 154: Brick 137 — Stage 014 (014-00-00-DPSK-Brain.txt: Fractal SubFacade, Gap-Junction Coupling, RGPCell & Spawn Contract)."""

from __future__ import annotations

from model_avatar import RadialGliaOriginLineageEngine


def main() -> None:
    engine = RadialGliaOriginLineageEngine()
    try:
        rep = engine.run_radial_glia_origin_session(session_id="verify_rgp_origin_brick137")
    finally:
        engine.close()

    assert rep.fractal_depth_3_succeeded is True
    assert rep.fractal_depth_4_blocked is True
    assert rep.gap_junction_isolated_hits == 0
    assert rep.gap_junction_coupled_hits == 2
    assert rep.gap_junction_accuracy_delta >= 0.99
    assert rep.rgp_evolving_neurons > 0
    assert rep.rgp_evolving_astrocytes > 0
    assert rep.rgp_evolving_alive_rgps > 0
    assert rep.rgp_phase_switch_tick > 0
    assert rep.rgp_frozen_neurons > rep.rgp_evolving_neurons
    assert rep.rgp_frozen_astrocytes == 0
    assert rep.rgp_inm_positions_observed == 4
    assert rep.bonsai_renewal_floor_preserved is True
    assert rep.spawned_specialists_persisted == rep.rgp_evolving_neurons
    assert rep.spawned_glial_controllers_persisted == rep.rgp_evolving_astrocytes
    assert rep.utility_u_rgp >= 0.99
    assert rep.rgp_ia_vs_best_baseline >= 2.20
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.lateral_bridges_wired == 3
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_rgp_verified is True
    assert rep.developmental_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 137 Radial Glia Origin & Lineage Engine (Suite 154): "
        f"real={rep.used_real_file} (file={rep.anchor_filename}, words={rep.anchor_words_ingested}, "
        f"MB={rep.anchor_bytes / (1024 * 1024):.2f}, sha={rep.anchor_sha256_prefix}), "
        f"fractal=(d3={rep.fractal_depth_3_succeeded}, d4_blocked={rep.fractal_depth_4_blocked}), "
        f"gap_junction={rep.gap_junction_isolated_hits}/{rep.gap_junction_held_out_total}->"
        f"{rep.gap_junction_coupled_hits}/{rep.gap_junction_held_out_total} (delta=+{rep.gap_junction_accuracy_delta:.2f}), "
        f"rgp_ev=(N={rep.rgp_evolving_neurons}, A={rep.rgp_evolving_astrocytes}, RGP={rep.rgp_evolving_alive_rgps}, switch_t={rep.rgp_phase_switch_tick}) "
        f"vs rgp_frozen=(N={rep.rgp_frozen_neurons}, A={rep.rgp_frozen_astrocytes}, plateau={rep.rgp_neuron_plateau_ratio:.4f}), "
        f"spawned=(spec={rep.spawned_specialists_persisted}, glia={rep.spawned_glial_controllers_persisted}), "
        f"U_rgp={rep.utility_u_rgp:.4f} vs (frozen={rep.frozen_neurogenesis_baseline_u:.4f}, "
        f"isolated={rep.isolated_domain_baseline_u:.4f}, IA_rgp={rep.rgp_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, bridges={rep.lateral_bridges_wired}/3, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_rgp_verified}, "
        f"vetoed={rep.developmental_ethics_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
