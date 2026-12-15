"""Verification Suite 152: Brick 135 — 012_Code (Invariant Subspace Drift, Sparse Hebbian Engrams & Open-Worlds Live Federation)."""

from __future__ import annotations

from model_avatar import OpenWorldsFederationSubspaceEngine, ROOM_HEAD_FORMAT


def main() -> None:
    engine = OpenWorldsFederationSubspaceEngine()
    try:
        rep = engine.run_federation_subspace_session(session_id="verify_federation_brick135")
    finally:
        engine.close()

    assert rep.drift_steps_evaluated == 6
    assert rep.max_full_space_drift >= 1.0
    assert rep.max_invariant_subspace_error < 1e-8
    assert rep.invariant_conservation_rate == 1.0
    assert rep.hebbian_patterns_stored == 4
    assert rep.hebbian_exact_recalls == 4
    assert rep.hebbian_recall_rate == 1.0
    assert rep.federation_transits_verified == 4
    assert rep.federation_transits_total == 4
    assert rep.room_head_format == ROOM_HEAD_FORMAT
    assert rep.utility_u_federation >= 0.99
    assert rep.federation_ia_vs_best_baseline >= 2.15
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.lateral_bridges_wired == 3
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_federation_verified is True
    assert rep.federation_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0
    if rep.used_real_files:
        assert rep.stage_012_files_cataloged == 11

    print(
        f"[PASS] Brick 135 Open-Worlds Federation & Invariant Subspace (Suite 152): "
        f"real={rep.used_real_files} (anchor_words={rep.anchor_words_ingested}, "
        f"stage012_files={rep.stage_012_files_cataloged}, stage012_MB={rep.stage_012_total_bytes / (1024 * 1024):.2f}), "
        f"drift_max={rep.max_full_space_drift:.4f} (inv_err={rep.max_invariant_subspace_error:.1e}, cons={rep.invariant_conservation_rate:.2f}), "
        f"hebbian={rep.hebbian_exact_recalls}/{rep.hebbian_patterns_stored}, "
        f"transits={rep.federation_transits_verified}/{rep.federation_transits_total} ({rep.room_head_format}), "
        f"U_fed={rep.utility_u_federation:.4f} vs (basis_locked={rep.basis_locked_baseline_u:.4f}, "
        f"silo={rep.unfederated_silo_baseline_u:.4f}, IA_fed={rep.federation_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, bridges={rep.lateral_bridges_wired}/3, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_federation_verified}, "
        f"vetoed={rep.federation_ethics_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
