"""Verification Suite 155: Brick 138 — Stage 014 (014-01-00-GMNI-NeuroMod.txt: Parallel Lineage Divergence, Outline Homology & 5-Seed Chemical-Glial Apoptosis)."""

from __future__ import annotations

from model_avatar import ParallelLineageDivergenceEngine


def main() -> None:
    engine = ParallelLineageDivergenceEngine()
    try:
        rep = engine.run_parallel_lineage_session(session_id="verify_parallel_lineage_brick138")
    finally:
        engine.close()

    assert rep.shared_outline_cosine_homology >= 0.85
    assert rep.full_spectrum_jsd_divergence >= 0.04
    assert rep.speciation_axis_gap >= 0.55
    assert rep.five_seed_count == 5
    assert rep.five_seed_passed == 5
    assert rep.five_seed_all_o1_bounded is True
    assert rep.five_seed_all_bonsai_intact is True
    assert rep.five_seed_mean_glion_anchor_retention == 1.0
    assert rep.five_seed_mean_glion_anchor_retention > rep.five_seed_mean_fifo_anchor_retention
    assert rep.five_seed_mean_glion_score > rep.five_seed_mean_hoarder_score
    assert rep.five_seed_mean_glion_score > rep.five_seed_mean_fifo_score
    assert rep.utility_u_lineage >= 0.99
    assert rep.lineage_ia_vs_best_baseline >= 2.00
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.lateral_bridges_wired == 3
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_lineage_verified is True
    assert rep.lineage_integrity_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0
    if rep.used_real_file:
        assert rep.neuromod_versions_detected >= 100
        assert rep.neuromod_rungs_detected >= 200

    print(
        f"[PASS] Brick 138 Parallel Lineage Divergence & 5-Seed Apoptosis (Suite 155): "
        f"real={rep.used_real_file} (file={rep.anchor_filename}, words={rep.anchor_words_ingested}, "
        f"MB={rep.anchor_bytes / (1024 * 1024):.2f}, sha={rep.anchor_sha256_prefix}, "
        f"nm_v={rep.neuromod_versions_detected}, nm_rungs={rep.neuromod_rungs_detected}), "
        f"homology_cos={rep.shared_outline_cosine_homology:.4f}, jsd={rep.full_spectrum_jsd_divergence:.4f}, "
        f"spec_gap={rep.speciation_axis_gap:.4f}, "
        f"5seed={rep.five_seed_passed}/{rep.five_seed_count} "
        f"(cap={rep.five_seed_capacity_cap}, o1={rep.five_seed_all_o1_bounded}, bonsai={rep.five_seed_all_bonsai_intact}, "
        f"anchor_ret={rep.five_seed_mean_glion_anchor_retention:.2f} vs fifo={rep.five_seed_mean_fifo_anchor_retention:.2f}, "
        f"score={rep.five_seed_mean_glion_score:.4f} vs hoarder={rep.five_seed_mean_hoarder_score:.4f}/fifo={rep.five_seed_mean_fifo_score:.4f}), "
        f"U_lin={rep.utility_u_lineage:.4f} vs (clone={rep.verbatim_clone_baseline_u:.4f}, "
        f"hoarder={rep.unbounded_hoarder_baseline_u:.4f}, IA_lin={rep.lineage_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, bridges={rep.lateral_bridges_wired}/3, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_lineage_verified}, "
        f"vetoed={rep.lineage_integrity_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
