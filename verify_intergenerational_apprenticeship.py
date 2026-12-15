"""Verification Suite 130: Brick 112 — IntergenerationalApprenticeshipEngine (Gen-1 Oak Mentors Gen-2 Acorn to Surpass)."""

from __future__ import annotations

from model_avatar import IntergenerationalApprenticeshipEngine


def main() -> None:
    eng = IntergenerationalApprenticeshipEngine()
    rep = eng.run_apprenticeship()

    assert rep.epochs_completed == 6
    assert rep.inherited_library_nodes == 28
    assert rep.gen2_final_library_nodes == 29
    assert rep.apprentice_surpassed_mentor is True
    assert rep.apprentice_final_mastery > rep.mentor_final_mastery
    assert rep.apprentice_final_mastery > rep.orphan_final_mastery
    assert rep.apprentice_final_originality >= 0.85
    assert rep.apprentice_fitness > rep.orphan_fitness
    assert rep.apprentice_fitness > rep.clone_fitness
    assert rep.intergenerational_ia_vs_best_baseline >= 1.45
    assert rep.gen2_zoom_verified_after_reopen is True
    assert rep.mentorship_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 112 IntergenerationalApprenticeshipEngine (Suite 130): "
        f"M_gen2={rep.apprentice_final_mastery:.3f} > M_mentor={rep.mentor_final_mastery:.2f} "
        f"(orphan={rep.orphan_final_mastery:.3f}), O_gen2={rep.apprentice_final_originality:.3f} "
        f"(clone={rep.clone_final_originality:.2f}), U_gen={rep.apprentice_fitness:.4f} vs "
        f"(orphan={rep.orphan_fitness:.4f}, clone={rep.clone_fitness:.4f}, IA_gen={rep.intergenerational_ia_vs_best_baseline:.4f}), "
        f"library={rep.inherited_library_nodes}->{rep.gen2_final_library_nodes} (reopen_zoom={rep.gen2_zoom_verified_after_reopen}), "
        f"vetoed={rep.mentorship_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
