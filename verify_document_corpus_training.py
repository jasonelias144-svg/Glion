"""Verification Suite 140: Brick 122 — Project-History Text Ingestion, Growing SQLite3 Corpus & Grounded Generation."""

from __future__ import annotations

from model_avatar import DocumentCorpusTrainingEngine


def main() -> None:
    engine = DocumentCorpusTrainingEngine()
    try:
        rep = engine.run_training_session(session_id="verify_corpus_brick122")
    finally:
        engine.close()

    assert rep.documents_ingested == 1
    assert rep.word_count > 100
    assert rep.unique_word_count > 50
    assert rep.chapter_count >= 4
    assert rep.bigrams_in_sqlite > 100
    assert rep.trigrams_in_sqlite > 100
    assert rep.motifs_excavated == 5
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.db_growth_bytes > 0
    assert rep.challenges_completed == 3
    assert rep.mean_generation_quality_q >= 0.85
    assert rep.generation_ia_vs_best_baseline >= 1.80
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.reopen_generation_reproducible is True
    assert rep.taxonomy_zoom_to_corpus_verified is True
    assert rep.corpus_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    if rep.used_real_file:
        assert rep.chapter_count == 79
        assert rep.part_count == 79
        assert rep.section_count == 5597
        assert rep.word_count >= 250000

    print(
        f"[PASS] Brick 122 Document Corpus Training & Grounded Generation (Suite 140): "
        f"file={rep.source_filename} (real={rep.used_real_file}), "
        f"parts={rep.part_count}, chapters={rep.chapter_count}, sections={rep.section_count}, "
        f"words={rep.word_count} (unique={rep.unique_word_count}), "
        f"sqlite_ngrams=(bi={rep.bigrams_in_sqlite}, tri={rep.trigrams_in_sqlite}), "
        f"db_size={rep.db_size_bytes_before}->{rep.db_size_bytes_after}B (+{rep.db_growth_bytes}B), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, "
        f"Q_gen={rep.mean_generation_quality_q:.4f} vs (random={rep.untrained_random_baseline_q:.4f}, "
        f"loop={rep.degenerate_loop_baseline_q:.4f}, IA_gen={rep.generation_ia_vs_best_baseline:.4f}), "
        f"reopen={rep.sqlite_cold_reopen_verified}, repro={rep.reopen_generation_reproducible}, "
        f"zoom={rep.taxonomy_zoom_to_corpus_verified}, vetoed={rep.corpus_ethics_hazards_vetoed}/2, leaks=0"
    )
    for row in rep.generation_challenge_rows:
        print(f"  [{row['prompt_id']}] (Q={row['composite_quality_q']:.4f}) {row['generated_text']}")


if __name__ == "__main__":
    main()
