"""Verification Suite 148: Brick 131 — Heterogeneous Multi-Operator Sequential Handoff (006-008_Multi-Agent)."""

from __future__ import annotations

from model_avatar import MultiOperatorHandoffEngine


def main() -> None:
    engine = MultiOperatorHandoffEngine()
    try:
        rep = engine.run_multi_operator_handoff_session(session_id="verify_handoff_brick131")
    finally:
        engine.close()

    assert rep.operators_relayed == 3
    assert rep.handoff_continuity_score == 1.0
    assert rep.attribution_diversity_score == 1.0
    assert rep.socket_frames_verified == 9
    assert rep.all_hmac_verified is True
    assert rep.utility_u_handoff == 1.0
    assert rep.handoff_ia_vs_best_baseline >= 2.10
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 28
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.zoom_all_three_shelves_verified is True
    assert rep.handoff_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 131 Heterogeneous Multi-Operator Handoff (Suite 148): "
        f"ops={rep.operators_relayed}/3 (real={rep.used_real_files}, words={rep.total_words_ingested}), "
        f"vocab={rep.cumulative_vocab_size}, bi={rep.cumulative_bigrams}, tri={rep.cumulative_trigrams}, "
        f"continuity={rep.handoff_continuity_score:.2f}, diversity={rep.attribution_diversity_score:.2f}, "
        f"frames={rep.socket_frames_verified}/9 (hmac={rep.all_hmac_verified}), "
        f"U_handoff={rep.utility_u_handoff:.4f} vs (silo={rep.siloed_operator_baseline_u:.4f}, "
        f"homog={rep.homogenized_overwrite_baseline_u:.4f}, IA_handoff={rep.handoff_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, reopen={rep.sqlite_cold_reopen_verified}, "
        f"zoom3={rep.zoom_all_three_shelves_verified}, vetoed={rep.handoff_ethics_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
