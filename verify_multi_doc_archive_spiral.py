"""Verification Suite 145: Brick 128 — Cumulative Multi-Document SQLite3 Spiral (Living Codex + 003_Language LRL)."""

from __future__ import annotations

from model_avatar import MultiDocArchiveSpiralEngine


def main() -> None:
    engine = MultiDocArchiveSpiralEngine()
    try:
        rep = engine.run_archive_spiral_session(session_id="verify_spiral_brick128")
    finally:
        engine.close()

    assert rep.documents_ingested == 2
    assert rep.vocab_after_doc2 > rep.vocab_after_doc1
    assert rep.bigrams_after_doc2 > rep.bigrams_after_doc1
    assert rep.trigrams_after_doc2 > rep.trigrams_after_doc1
    assert rep.db_bytes_after_doc2 > rep.db_bytes_after_doc1
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 27
    assert rep.codex_retention_ratio >= 0.90
    assert rep.mean_cross_generation_q >= 0.85
    assert rep.utility_u_spiral >= 0.92
    assert rep.spiral_ia_vs_best_baseline >= 2.20
    assert rep.invariants_excavated == 6
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.zoom_both_shelves_verified is True
    assert rep.spiral_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 128 Multi-Doc Archive Spiral (Suite 145): "
        f"docs={rep.documents_ingested} (real={rep.used_real_files}), "
        f"vocab={rep.vocab_after_doc1}->{rep.vocab_after_doc2} (+{rep.new_vocab_added}), "
        f"bi={rep.bigrams_after_doc1}->{rep.bigrams_after_doc2}, "
        f"tri={rep.trigrams_after_doc1}->{rep.trigrams_after_doc2}, "
        f"db={rep.db_bytes_after_doc1}->{rep.db_bytes_after_doc2}B (+{rep.db_growth_doc2_bytes}B), "
        f"bridge={rep.cross_corpus_bridge_density:.4f}, retain={rep.codex_retention_ratio:.4f}, "
        f"Q_cross={rep.mean_cross_generation_q:.4f}, U_spiral={rep.utility_u_spiral:.4f} "
        f"vs (overwrite={rep.overwrite_amnesia_baseline_u:.4f}, random={rep.untrained_random_baseline_u:.4f}, "
        f"IA_spiral={rep.spiral_ia_vs_best_baseline:.4f}), nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom_both={rep.zoom_both_shelves_verified}, "
        f"vetoed={rep.spiral_ethics_hazards_vetoed}/2, leaks=0"
    )
    for row in rep.cross_generation_rows:
        print(f"  [{row['prompt_id']}] (Q={row['composite_quality_q']:.4f}) {row['generated_text']}")


if __name__ == "__main__":
    main()
