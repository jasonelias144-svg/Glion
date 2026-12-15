"""Verification Suite 160: Brick 143 — Focused Glion Training Plan & Continual-Learning Guardrails (014-02-01-GMNI-NeuroMod.txt)."""

from __future__ import annotations

from model_avatar import FocusedCurriculumGuardrailEngine


def main() -> None:
    engine = FocusedCurriculumGuardrailEngine()
    try:
        rep = engine.run_curriculum_session(session_id="verify_focused_curriculum_guardrail_brick143")
    finally:
        engine.close()

    assert rep.rounds_detected_in_text == 6
    assert rep.overparam_proposals_blocked == 2
    assert rep.approved_micro_adapter_ratio >= 20.0
    assert abs(rep.record1_loss_drop_nats - (-1.3290)) < 1e-4
    assert rep.replay_triggered_on_regression is True
    assert abs(rep.arm_b_val_gain_nats - (-0.0249)) < 1e-4
    assert abs(rep.recorded_entropy_lift - 0.0649) < 1e-4
    assert rep.delta_max_abs_diff == 0.0
    assert rep.delta_compression_ratio < 0.35
    assert rep.projected_release_mb <= 150.0
    assert rep.glion_phases_compiled == 4
    assert rep.boundary_accuracy == 1.0
    assert rep.audits_passed == 5
    assert rep.audits_total == 5
    assert rep.utility_u_curr >= 0.99
    assert rep.curr_ia_vs_best_baseline >= 2.00
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.lateral_bridges_wired == 3
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_curr_verified is True
    assert rep.curr_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 143 Focused Curriculum & Guardrails (Suite 160): "
        f"real={rep.used_real_file} (file={rep.anchor_filename}, words={rep.anchor_words_ingested}, "
        f"MB={rep.anchor_bytes / (1024 * 1024):.3f}, sha={rep.anchor_sha256_prefix}, rounds_txt={rep.rounds_detected_in_text}), "
        f"audits={rep.audits_passed}/{rep.audits_total} "
        f"(ratio={rep.approved_micro_adapter_ratio:.2f}, blocked={rep.overparam_proposals_blocked}/2, "
        f"rec1_drop={rep.record1_loss_drop_nats:.4f}, replay={rep.replay_triggered_on_regression}, "
        f"armB_gain={rep.arm_b_val_gain_nats:.4f}, ent_lift=+{rep.recorded_entropy_lift:.4f}, "
        f"delta_diff={rep.delta_max_abs_diff:.1e}, comp={rep.delta_compression_ratio:.4f}, "
        f"pkg={rep.projected_release_mb:.2f}MB<=150MB, phases={rep.glion_phases_compiled}, "
        f"boundary_acc={rep.boundary_accuracy:.2f}), "
        f"U_curr={rep.utility_u_curr:.4f} vs (overparam={rep.unchecked_overparam_baseline_u:.4f}, "
        f"noReplay={rep.no_replay_no_boundary_baseline_u:.4f}, IA_curr={rep.curr_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, bridges={rep.lateral_bridges_wired}/3, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_curr_verified}, "
        f"vetoed={rep.curr_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
