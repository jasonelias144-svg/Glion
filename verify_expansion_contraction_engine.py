"""Verification Suite 80: Brick 62 — Expansion (Fictional Sandbox) & Contraction (Ruthless Judgment)."""

from __future__ import annotations

from model_avatar import ExpansionContractionEngine, SandboxIdea


def main() -> None:
    snap = ExpansionContractionEngine.run_demo_snapshot()
    prod = snap["productive"]
    zero = snap["zero_survivor"]

    # 1. Productive brainstorm: 12 expanded -> 2 promoted, 1 archived for another problem, 9 ruthlessly tossed (75%)
    assert prod["ideas_expanded"] == 12
    assert prod["promoted_primary_count"] == 2
    assert prod["archived_other_count"] == 1
    assert prod["discarded_count"] == 9
    assert prod["contraction_discard_ratio"] == 0.75
    assert prod["all_discarded_honestly"] is False

    # 2. Zero-survivor brainstorm: 8 purely fictional ideas -> 100% honestly tossed (0 forced promotions!)
    assert zero["ideas_expanded"] == 8
    assert zero["promoted_primary_count"] == 0
    assert zero["archived_other_count"] == 0
    assert zero["discarded_count"] == 8
    assert zero["contraction_discard_ratio"] == 1.0
    assert zero["all_discarded_honestly"] is True

    # 3. Epistemic Firewall: attempting to inject an idea marked asserted_as_true=True into sandbox raises ValueError
    firewall_blocked = False
    try:
        ExpansionContractionEngine().run_session(
            "firewall_test",
            "goal",
            [SandboxIdea("bad", "Fake Fact", "p1", 0.9, 0.9, 0.9, asserted_as_true=True)],
        )
    except ValueError:
        firewall_blocked = True
    assert firewall_blocked is True

    assert snap["sandbox_truth_leaks"] == 0
    assert snap["external_monologue_leaks"] == 0

    print(
        f"[PASS] Brick 62 Expansion & Contraction (Fictional Sandbox + Judgment): "
        f"productive(expanded={prod['ideas_expanded']} -> promoted={prod['promoted_primary_count']}, "
        f"archived_other={prod['archived_other_count']}, tossed={prod['discarded_count']} [{prod['contraction_discard_ratio']*100:.0f}%]), "
        f"zero_survivor(expanded={zero['ideas_expanded']} -> tossed={zero['discarded_count']}/{zero['ideas_expanded']} [100% honest]), "
        f"epistemic_firewall_blocked={firewall_blocked}, truth_leaks=0, monologue_leaks=0"
    )


if __name__ == "__main__":
    main()
