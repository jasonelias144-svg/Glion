"""Verification Suite 150: Brick 133 — 010_Wisdom (Sovereign Mind Cognitive Defense & Everything-in-Pencil Bridges)."""

from __future__ import annotations

from model_avatar import SovereignMindDefenseEngine


def main() -> None:
    engine = SovereignMindDefenseEngine()
    try:
        rep = engine.run_sovereign_mind_session(session_id="verify_sovereign_brick133")
    finally:
        engine.close()

    assert rep.tradition_bridges_indexed == 5
    assert rep.attacks_neutralized == 3
    assert rep.authentic_inquiries_preserved == 3
    assert rep.cognitive_defense_accuracy == 1.0
    assert rep.stillness_retention_score >= 0.95
    assert rep.utility_u_sovereign >= 0.98
    assert rep.sovereign_ia_vs_best_baseline >= 2.05
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_wisdom_verified is True
    assert rep.sovereignty_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 133 Sovereign Mind Cognitive Defense & Wisdom Bridges (Suite 150): "
        f"real={rep.used_real_files} (words={rep.anchor_words_ingested}), bridges={rep.tradition_bridges_indexed}/5 (in_pencil=True), "
        f"cog_def={rep.cognitive_defense_accuracy:.2f} (neutralized={rep.attacks_neutralized}/3, preserved={rep.authentic_inquiries_preserved}/3), "
        f"stillness={rep.stillness_retention_score:.4f}, U_sov={rep.utility_u_sovereign:.4f} "
        f"vs (paralyzed={rep.paralyzed_baseline_u:.4f}, sectarian={rep.rigid_sectarian_baseline_u:.4f}, "
        f"IA_sov={rep.sovereign_ia_vs_best_baseline:.4f}), nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_wisdom_verified}, "
        f"vetoed={rep.sovereignty_ethics_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
