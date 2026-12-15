"""Verification Suite 133: Brick 115 — Generational Schism & Constitutional Reconciliation."""

from __future__ import annotations

from model_avatar import EpistemicSchismReconciliationEngine


def main() -> None:
    engine = EpistemicSchismReconciliationEngine()
    rep = engine.run_reconciliation(session_id="verify_schism_v46")

    assert rep.mediation_rounds_completed == 4
    assert rep.starting_library_nodes == 31
    assert rep.final_library_nodes == 32
    assert rep.amendment_discipline_id == "constitutional_pluralism_epistemology"
    assert rep.initial_schism_distance >= 0.85
    assert rep.final_schism_distance <= 0.22
    assert rep.constructive_plurality_preserved is True
    assert rep.final_joint_balance >= 0.88
    assert rep.final_minority_voice_preservation >= 0.90
    assert all(row["both_schools_zoom_verified"] for row in rep.round_rows)
    assert rep.both_schools_verified_amendment_after_reopen is True
    assert rep.reconciliation_fitness >= 0.92
    assert rep.reconciliation_ia_vs_best_baseline >= 1.80
    assert rep.constitutional_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 115 Generational Schism & Constitutional Reconciliation (Suite 133): "
        f"rounds=4, nodes={rep.starting_library_nodes}->{rep.final_library_nodes}, "
        f"D={rep.initial_schism_distance:.3f}->{rep.final_schism_distance:.3f} "
        f"(plurality={rep.constructive_plurality_preserved}), "
        f"balance={rep.final_joint_balance:.3f}, P_min={rep.final_minority_voice_preservation:.2f}, "
        f"U_recon={rep.reconciliation_fitness:.4f} vs (suppress={rep.suppression_baseline_fitness:.4f}, "
        f"fork={rep.fork_baseline_fitness:.4f}, IA_recon={rep.reconciliation_ia_vs_best_baseline:.4f}), "
        f"reopen_zoom=2/2, vetoed={rep.constitutional_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
