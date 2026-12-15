"""Verification Suite 147: Brick 130 — Mode 2 -> Mode 1 Reverse Transfer & Long-Term Memory Beyond Context Windows (005_Method)."""

from __future__ import annotations

from model_avatar import SymbioticMemoryRecallEngine


def main() -> None:
    engine = SymbioticMemoryRecallEngine()
    try:
        rep = engine.run_symbiotic_recall_session(session_id="verify_symbiotic_brick130")
    finally:
        engine.close()

    assert rep.evicted_epochs_in_sqlite == 3
    assert rep.glion_to_operator_packets == 4
    assert rep.operator_to_glion_packets == 2
    assert rep.socket_hmac_verified is True
    assert rep.evicted_epoch_recall_rate == 1.0
    assert rep.docked_operator_mean_score > rep.amnesic_operator_mean_score
    assert rep.reverse_transfer_uplift_delta >= 0.55
    assert rep.utility_u_symbiosis >= 0.95
    assert rep.symbiosis_ia_vs_best_baseline >= 2.30
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_method_verified is True
    assert rep.memory_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 130 Mode 2 -> Mode 1 Symbiotic Memory Recall (Suite 147): "
        f"file={rep.source_filename} (real={rep.used_real_file}, words={rep.doc_word_count}), "
        f"socket=(glion->op:{rep.glion_to_operator_packets}, op->glion:{rep.operator_to_glion_packets}, hmac={rep.socket_hmac_verified}), "
        f"evicted_recall={rep.evicted_epoch_recall_rate:.2f}, "
        f"Op_amnesic={rep.amnesic_operator_mean_score:.4f} -> Op_docked={rep.docked_operator_mean_score:.4f} "
        f"(delta=+{rep.reverse_transfer_uplift_delta:.4f}), "
        f"U_symb={rep.utility_u_symbiosis:.4f} vs (amnesic={rep.amnesic_silo_baseline_u:.4f}, "
        f"noise={rep.noise_flood_baseline_u:.4f}, IA_symb={rep.symbiosis_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, reopen={rep.sqlite_cold_reopen_verified}, "
        f"zoom={rep.taxonomy_zoom_to_method_verified}, vetoed={rep.memory_ethics_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
