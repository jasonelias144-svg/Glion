"""Verification Suite 151: Brick 134 — 011_Opposites (A Mathematical Theory of Opposites v20 + 18-File Archive Catalog)."""

from __future__ import annotations

from model_avatar import MathematicalOppositesAtlasEngine


def main() -> None:
    engine = MathematicalOppositesAtlasEngine()
    try:
        rep = engine.run_opposites_atlas_session(session_id="verify_amto_brick134")
    finally:
        engine.close()

    assert rep.claim_status_labels_indexed == 10
    assert rep.registered_results_indexed == 22
    assert rep.theorem_checks_passed == 5
    assert rep.theorem_checks_total == 5
    assert rep.hexagram_group_order == 24
    assert rep.hexagram_fixed_incidences == 192
    assert rep.hexagram_burnside_orbits == 8
    assert len(rep.grounded_generations) == 3
    assert all(len(g["generated_text"].split()) >= 4 for g in rep.grounded_generations)
    assert rep.utility_u_amto >= 0.99
    assert rep.amto_ia_vs_best_baseline >= 2.15
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.lateral_bridges_wired == 3
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_amto_verified is True
    assert rep.epistemic_rigor_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0
    if rep.used_real_master_file:
        assert rep.stage_011_files_cataloged == 18

    print(
        f"[PASS] Brick 134 Mathematical Opposites Atlas & AMTO v20 (Suite 151): "
        f"real={rep.used_real_master_file} (master_words={rep.master_words_ingested}, "
        f"stage011_files={rep.stage_011_files_cataloged}, stage011_MB={rep.stage_011_total_bytes / (1024 * 1024):.2f}), "
        f"labels={rep.claim_status_labels_indexed}/10, G_register={rep.registered_results_indexed}/22, "
        f"theorems={rep.theorem_checks_passed}/{rep.theorem_checks_total} "
        f"(hex_G={rep.hexagram_group_order}, Fix={rep.hexagram_fixed_incidences}, orbits={rep.hexagram_burnside_orbits}), "
        f"U_amto={rep.utility_u_amto:.4f} vs (slogan={rep.slogan_analogy_baseline_u:.4f}, "
        f"binary={rep.single_flag_binary_baseline_u:.4f}, IA_amto={rep.amto_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, bridges={rep.lateral_bridges_wired}/3, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_amto_verified}, "
        f"vetoed={rep.epistemic_rigor_hazards_vetoed}/2, leaks=0"
    )
    for g in rep.grounded_generations:
        print(f"  [GEN:{g['prompt']}] {g['generated_text']}")


if __name__ == "__main__":
    main()
