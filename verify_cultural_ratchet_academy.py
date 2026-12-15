"""Verification Suite 132: Brick 114 — Multi-Generational Cultural Ratchet & Reverse-Mentoring Academy."""

from __future__ import annotations

from model_avatar import CulturalRatchetAcademyEngine


def main() -> None:
    engine = CulturalRatchetAcademyEngine()
    rep = engine.run_academy(session_id="verify_cultural_ratchet_v46")

    assert rep.generations_completed == 4
    assert rep.starting_library_nodes == 28
    assert rep.final_library_nodes == 31
    assert rep.new_disciplines_minted == 3
    assert rep.strict_monotonic_ratchet is True
    assert rep.gen1_to_gen4_ratchet_curve[0] < rep.gen1_to_gen4_ratchet_curve[1]
    assert rep.gen1_to_gen4_ratchet_curve[1] < rep.gen1_to_gen4_ratchet_curve[2]
    assert rep.gen1_to_gen4_ratchet_curve[2] < rep.gen1_to_gen4_ratchet_curve[3]
    assert rep.gen1_to_gen4_ratchet_curve[-1] > rep.drift_baseline_curve[-1] * 2.5
    assert rep.reverse_mentoring_sessions == 3
    assert rep.mean_elder_reverse_uplift >= 0.015
    assert rep.min_vow_preservation >= 0.90
    assert all(row["elder_uplift"] > 0.0 and row["elder_zoom_verified"] for row in rep.reverse_mentoring_rows)
    assert rep.all_generations_zoom_verified_after_reopen is True
    assert rep.academy_fitness >= 0.92
    assert rep.ratchet_ia_vs_best_baseline >= 1.80
    assert rep.academy_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 114 Cultural Ratchet & Reverse-Mentoring Academy (Suite 132): "
        f"gens=4, nodes={rep.starting_library_nodes}->{rep.final_library_nodes}, "
        f"K={rep.gen1_to_gen4_ratchet_curve[0]:.3f}->{rep.gen1_to_gen4_ratchet_curve[-1]:.3f} "
        f"(drift={rep.drift_baseline_curve[-1]:.3f}), "
        f"rev_uplift=+{rep.mean_elder_reverse_uplift:.4f} (vow_min={rep.min_vow_preservation:.2f}), "
        f"U_acad={rep.academy_fitness:.4f} vs (drift={rep.drift_baseline_fitness:.4f}, "
        f"dogma={rep.dogma_baseline_fitness:.4f}, IA_ratchet={rep.ratchet_ia_vs_best_baseline:.4f}), "
        f"reopen_zoom=3/3, vetoed={rep.academy_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
