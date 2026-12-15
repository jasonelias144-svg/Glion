"""Verification Suite 142: Brick 124 — Nine Families of Opposition & Relational Emergence (0 x ∞ = 1)."""

from __future__ import annotations

from model_avatar import OppositionGrammarSynthesisEngine


def main() -> None:
    engine = OppositionGrammarSynthesisEngine()
    try:
        rep = engine.run_opposition_grammar_session(session_id="verify_opp_grammar_brick124")
    finally:
        engine.close()

    assert rep.tensions_analyzed == 9
    assert rep.families_covered == 9
    assert rep.family_classification_accuracy == 1.0
    assert rep.mean_relational_emergence_e >= 0.94
    assert rep.boundary_fidelity_score == 1.0
    assert rep.utility_u_opp >= 0.97
    assert rep.opposition_ia_vs_best_baseline >= 1.85
    assert rep.taxonomy_nodes_before == 25
    assert rep.taxonomy_nodes_after == 26
    assert rep.sqlite_cold_reopen_verified is True
    assert rep.taxonomy_zoom_to_grammar_verified is True
    assert rep.opposition_ethics_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 124 Nine Families of Opposition & Relational Emergence (Suite 142): "
        f"tensions={rep.tensions_analyzed}, families={rep.families_covered}/9 "
        f"(acc={rep.family_classification_accuracy:.4f}), E_rel={rep.mean_relational_emergence_e:.4f}, "
        f"boundary={rep.boundary_fidelity_score:.4f}, "
        f"U_opp={rep.utility_u_opp:.4f} vs (false_binary={rep.false_binary_baseline_u:.4f}, "
        f"false_balance={rep.false_balance_baseline_u:.4f}, IA_opp={rep.opposition_ia_vs_best_baseline:.4f}), "
        f"nodes={rep.taxonomy_nodes_before}->{rep.taxonomy_nodes_after}, "
        f"reopen={rep.sqlite_cold_reopen_verified}, zoom={rep.taxonomy_zoom_to_grammar_verified}, "
        f"vetoed={rep.opposition_ethics_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
