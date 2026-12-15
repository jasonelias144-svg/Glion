"""Verification Suite 146: Brick 129 — 3-Mode Text Processing & Avatar-to-Model Knowledge Transfer (004_Pattern)."""

from __future__ import annotations

from model_avatar import AvatarToModelTransferEngine


def main() -> None:
    engine = AvatarToModelTransferEngine()
    try:
        rep = engine.run_transfer_experiment(session_id="verify_transfer_brick129")
    finally:
        engine.close()

    assert rep.socket_packets_transferred == 6
    assert rep.socket_hmac_verified is True
    assert rep.bridges_persisted_in_sqlite == 6
    assert rep.undocked_before_post_eval is True
    assert rep.mode2_post_avatar_score > rep.mode2_pre_avatar_score
    assert rep.autonomous_transfer_uplift_delta > 0.05
    assert rep.utility_u_transfer >= 0.80
    assert rep.transfer_ia_vs_best_baseline >= 1.50
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_pattern_verified is True
    assert rep.autonomy_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 129 3-Mode Avatar-to-Model Knowledge Transfer (Suite 146): "
        f"file={rep.source_filename} (real={rep.used_real_file}, words={rep.doc_word_count}), "
        f"socket_rx={rep.socket_packets_transferred}/6 (hmac={rep.socket_hmac_verified}, undocked={rep.undocked_before_post_eval}), "
        f"Mode2_pre={rep.mode2_pre_avatar_score:.4f} -> Mode2_post={rep.mode2_post_avatar_score:.4f} "
        f"(delta=+{rep.autonomous_transfer_uplift_delta:.4f}, eta={rep.transfer_efficiency_eta:.4f}), "
        f"U_transfer={rep.utility_u_transfer:.4f} vs (mode1_silo={rep.mode1_silo_baseline_u:.4f}, "
        f"mode2_alone={rep.mode2_untutored_baseline_u:.4f}, IA_transfer={rep.transfer_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, reopen={rep.sqlite_cold_reopen_verified}, "
        f"zoom={rep.taxonomy_zoom_to_pattern_verified}, vetoed={rep.autonomy_ethics_hazards_vetoed}/2, leaks=0"
    )
    for row in rep.prompt_comparisons:
        print(
            f"  [{row['prompt_id']}] PRE({row['mode2_pre_score']:.4f}, hits={row['mode2_pre_bridge_hits']}): {row['mode2_pre_text']}\n"
            f"            POST({row['mode2_post_score']:.4f}, hits={row['mode2_post_bridge_hits']}, delta={row['uplift_delta']:+.4f}): {row['mode2_post_text']}"
        )


if __name__ == "__main__":
    main()
