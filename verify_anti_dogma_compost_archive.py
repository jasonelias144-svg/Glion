"""Verification Suite 141: Brick 123 — Anti-Dogma ?X Operator, 4-Tier Epistemic Ledger & Hall of Corrections."""

from __future__ import annotations

from model_avatar import AntiDogmaCompostArchiveEngine


def main() -> None:
    engine = AntiDogmaCompostArchiveEngine()
    try:
        rep = engine.run_anti_dogma_compost_session(session_id="verify_anti_dogma_brick123")
    finally:
        engine.close()

    assert rep.beliefs_audited == 8
    assert rep.dogmatic_traps_injected == 4
    assert rep.dogmatic_traps_caught == 4
    assert rep.false_positives_on_grounded == 0
    assert rep.hall_of_corrections_entries == 4
    assert rep.compost_wisdom_entries == 4
    assert rep.mean_calibration_accuracy >= 0.95
    assert rep.dogma_detection_rate == 1.0
    assert rep.mean_compost_wisdom_yield >= 0.85
    assert rep.utility_u_codex >= 0.95
    assert rep.codex_ia_vs_best_baseline >= 2.20
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_hall_verified is True
    assert rep.epistemic_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 123 Anti-Dogma ?X & Hall of Corrections (Suite 141): "
        f"audited={rep.beliefs_audited}, caught={rep.dogmatic_traps_caught}/{rep.dogmatic_traps_injected} "
        f"(fp={rep.false_positives_on_grounded}), hall={rep.hall_of_corrections_entries}, "
        f"compost={rep.compost_wisdom_entries} (yield={rep.mean_compost_wisdom_yield:.4f}), "
        f"cal_acc={rep.mean_calibration_accuracy:.4f}, "
        f"U_codex={rep.utility_u_codex:.4f} vs (oracle={rep.dogmatic_oracle_baseline_u:.4f}, "
        f"amnesic={rep.amnesic_wipe_baseline_u:.4f}, IA_codex={rep.codex_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_hall_verified}, "
        f"vetoed={rep.epistemic_ethics_hazards_vetoed}/2, leaks=0"
    )
    for row in rep.compost_rows:
        print(f"  [{row['compost_id']}] (yield={row['wisdom_yield']:.4f}) {row['distilled_wisdom']}")


if __name__ == "__main__":
    main()
