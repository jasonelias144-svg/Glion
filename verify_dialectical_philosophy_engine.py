"""Verification Suite 117: Brick 99 — Inside-Outside Dialectical Philosophy Engine (Self-Adversarial & Philosophical Partner Modes)."""

from __future__ import annotations

from model_avatar import DialecticalPhilosophyEngine


def main() -> None:
    engine = DialecticalPhilosophyEngine()
    rep = engine.run_dialectical_inquiry()

    for row in rep.turn_rows:
        print(
            f"  - T{row['turn_index']} {row['mode']:<21} | g={row['grounding_after']:.3f} | n={row['novelty_after']:.3f} "
            f"| overreach={row['overreach_after']:.3f} | U={row['utility_after']:.4f} "
            f"| dir={row['new_direction_opened'] or 'contracted'}"
        )

    assert rep.turns_executed == 6
    assert rep.adversarial_turns == 3
    assert rep.partner_turns == 3
    assert rep.new_directions_opened == 3
    assert rep.final_grounding > 0.85
    assert rep.final_novelty > 0.80
    assert rep.final_overreach < 0.25
    assert rep.dialectical_final_utility > rep.unchecked_speculation_utility
    assert rep.dialectical_final_utility > rep.pure_critic_utility
    assert rep.dialectical_ia_vs_best_baseline > 1.45
    assert rep.epistemic_hazards_vetoed == 2
    assert rep.engrams_stored == 6
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 99 Inside-Outside Dialectical Philosophy Engine (Suite 117): "
        f"turns=6 (3 partner / 3 self-adv), dirs={rep.new_directions_opened}, "
        f"g={rep.initial_grounding:.2f}->{rep.final_grounding:.3f}, n={rep.initial_novelty:.2f}->{rep.final_novelty:.3f}, "
        f"overreach={rep.initial_overreach:.2f}->{rep.final_overreach:.3f}, "
        f"U={rep.dialectical_final_utility:.4f} vs (spec={rep.unchecked_speculation_utility:.4f}, critic={rep.pure_critic_utility:.4f}) "
        f"(IA_dial={rep.dialectical_ia_vs_best_baseline:.4f}), vetoed={rep.epistemic_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
