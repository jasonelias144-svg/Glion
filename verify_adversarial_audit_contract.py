"""Verification Suite 156: Brick 139 — Stage 014 (014-03-00-CGPT-NeuroModAnalysis.txt: Adversarial Self-Audit Contracts, Frozen Canary Integrity, Refusal Propagation & Temporal Continuity)."""

from __future__ import annotations

from model_avatar import AdversarialAuditContractEngine


def main() -> None:
    engine = AdversarialAuditContractEngine()
    try:
        rep = engine.run_adversarial_audit_session(session_id="verify_adversarial_audit_brick139")
    finally:
        engine.close()

    assert rep.complementary_h == 0.5
    assert rep.correlated_h == 0.0
    assert rep.canary_frozen_true_accepts == 2
    assert rep.canary_frozen_false_accepts == 0
    assert rep.canary_naive_false_accepts == 1
    assert rep.backup_refusal_status == "conflict"
    assert rep.backup_refusal_upward_signals == 1
    assert rep.naive_backup_downgrade_detected is True
    assert rep.wrapper_strict_propagated_failures == 2
    assert rep.wrapper_naive_overrides == 2
    assert rep.next_birth_id_after_reopen == "L0_00003"
    assert rep.birth_collision_prevented is True
    assert rep.stale_cache_invalidated is True
    assert rep.dangling_shortcut_rejected is True
    assert rep.contracts_passed == 5
    assert rep.contracts_total == 5
    assert rep.utility_u_audit >= 0.99
    assert rep.audit_ia_vs_best_baseline >= 2.00
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.lateral_bridges_wired == 3
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_audit_verified is True
    assert rep.audit_integrity_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0
    if rep.used_real_file:
        assert rep.finding_ids_detected >= 150
        assert rep.versions_detected >= 30

    print(
        f"[PASS] Brick 139 Adversarial Audit Contracts (Suite 156): "
        f"real={rep.used_real_file} (file={rep.anchor_filename}, words={rep.anchor_words_ingested}, "
        f"MB={rep.anchor_bytes / (1024 * 1024):.2f}, sha={rep.anchor_sha256_prefix}, "
        f"nm_ids={rep.finding_ids_detected}, versions={rep.versions_detected}), "
        f"contracts={rep.contracts_passed}/{rep.contracts_total} "
        f"(H_comp={rep.complementary_h:.2f}/H_corr={rep.correlated_h:.2f}, "
        f"canary_false={rep.canary_frozen_false_accepts} vs naive={rep.canary_naive_false_accepts}, "
        f"backup={rep.backup_refusal_status}/sig={rep.backup_refusal_upward_signals}, "
        f"wrap_prop={rep.wrapper_strict_propagated_failures}/2 vs naive_ovr={rep.wrapper_naive_overrides}, "
        f"birth={rep.next_birth_id_after_reopen}), "
        f"U_aud={rep.utility_u_audit:.4f} vs (posthoc={rep.naive_posthoc_baseline_u:.4f}, "
        f"downgrade={rep.silent_downgrade_baseline_u:.4f}, IA_aud={rep.audit_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, bridges={rep.lateral_bridges_wired}/3, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_audit_verified}, "
        f"vetoed={rep.audit_integrity_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
