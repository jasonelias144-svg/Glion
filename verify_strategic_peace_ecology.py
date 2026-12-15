"""Verification Suite 149: Brick 132 — 009_Strategy (Unequal Field, Composition 301 Distortion & Peace Measure)."""

from __future__ import annotations

from model_avatar import StrategicPeaceEcologyEngine


def main() -> None:
    engine = StrategicPeaceEcologyEngine()
    try:
        rep = engine.run_strategic_peace_session(session_id="verify_strategy_brick132")
    finally:
        engine.close()

    assert rep.five_elements_indexed == 5
    assert rep.asymmetric_conservation_e >= 0.85
    assert rep.distortions_rejected == 3
    assert rep.authentic_signals_preserved == 3
    assert rep.composition_301_accuracy == 1.0
    assert rep.peace_measure_score >= 0.95
    assert rep.utility_u_peace >= 0.94
    assert rep.strategy_ia_vs_best_baseline >= 1.85
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_strategy_verified is True
    assert rep.strategy_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 132 Art of War & Peace Strategy Ecology (Suite 149): "
        f"real={rep.used_real_files} (words={rep.anchor_words_ingested}), elements={rep.five_elements_indexed}/5, "
        f"E_asym={rep.asymmetric_conservation_e:.4f} (cost={rep.strategic_expenditure:.0f}/{rep.metabolic_budget:.0f}), "
        f"comp301={rep.composition_301_accuracy:.2f} (rejected={rep.distortions_rejected}/3, preserved={rep.authentic_signals_preserved}/3), "
        f"peace={rep.peace_measure_score:.4f}, U_peace={rep.utility_u_peace:.4f} "
        f"vs (scorched={rep.scorched_earth_baseline_u:.4f}, naive={rep.naive_trust_baseline_u:.4f}, "
        f"IA_strat={rep.strategy_ia_vs_best_baseline:.4f}), nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_strategy_verified}, "
        f"vetoed={rep.strategy_ethics_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
